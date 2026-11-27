"""Rellenar fichas automáticamente con datos de Wikidata (la base de datos de la Wikipedia).

Por qué Wikidata:
    - Es pública y gratuita: no hace falta registrarse ni ninguna clave.
    - Tiene los nombres en español ("videojuego de acción", "Nintendo Switch"...).
    - Sus datos son de dominio público (licencia CC0): se pueden copiar sin pedir permiso.

Cómo funciona por dentro (tres peticiones HTTP a https://www.wikidata.org/w/api.php):
    1. Buscar elementos cuyo nombre se parezca al texto y que sean "videojuego" (Q7889).
    2. Pedir la ficha de esos elementos: nombre, fecha (P577), desarrolladora (P178), distribuidora (P123),
       género (P136), plataforma (P400) y modo de juego (P404).
    3. Las fichas no traen nombres sino códigos (Q5....), así que una última petición traduce esos códigos a texto.

En Wikidata cada dato es un "elemento" (Q + número) y cada tipo de dato una "propiedad" (P + número).
"""

from __future__ import annotations

import json
import re
import threading
import time
import urllib.parse
import urllib.request

from .. import NOMBRE_APP, VERSION
from ..config import CATEGORIAS, PLATAFORMAS
from .texto import normalizar

API = "https://www.wikidata.org/w/api.php"
# Wikidata pide que cada programa se identifique con un "User-Agent" propio y descriptivo
AGENTE = f"{NOMBRE_APP}/{VERSION} (biblioteca personal de videojuegos; Python urllib)"
DURACION_CACHE = 7 * 24 * 3600   # la misma búsqueda no se repite en una semana
VIDEOJUEGO = "Q7889"

P_FECHA, P_DESARROLLA, P_DISTRIBUYE, P_GENERO, P_PLATAFORMA, P_MODO = "P577", "P178", "P123", "P136", "P400", "P404"

# Cómo se traducen los géneros de Wikidata a tus categorías: si el nombre del género contiene
# alguna de estas palabras (en español o en inglés), se marca la categoría.
REGLAS_CATEGORIAS = [
    ("Acción", ["acción", "action"]),
    ("Aventura", ["aventura", "adventure"]),
    ("RPG", ["rol", "role-playing", "rpg"]),
    ("Estrategia", ["estrategia", "strategy"]),
    ("Deportes", ["deport", "sports"]),
    ("Plataformas", ["plataformas", "platform"]),
    ("Indie", ["independiente", "indie"]),
    ("Shooter", ["disparos", "shooter", "tirador"]),
    ("Fighting", ["lucha", "fighting", "pelea"]),
    ("Puzle", ["puzle", "puzzle", "lógica", "rompecabezas"]),
    ("Carreras", ["carreras", "racing"]),
    ("Simulación", ["simulación", "simulation", "simulador"]),
    ("Terror", ["terror", "horror"]),
    ("Metroidvania", ["metroidvania"]),
    ("Roguelike", ["roguelike", "roguelite", "rogue-lite"]),
    ("Cooperativo", ["cooperativ", "co-op"]),
]

# Y las plataformas de Wikidata a las tuyas (se comprueban en este orden)
REGLAS_PLATAFORMAS = [
    ("PlayStation 5", ["playstation 5"]),
    ("PlayStation 4", ["playstation 4"]),
    ("PlayStation 3", ["playstation 3"]),
    ("PSP", ["playstation portable"]),
    ("Xbox Series X/S", ["xbox series"]),
    ("Xbox One", ["xbox one"]),
    ("Nintendo Switch 2", ["switch 2"]),
    ("Nintendo Switch", ["nintendo switch"]),
    ("Game Boy Advance", ["game boy advance"]),
    ("PC", ["microsoft windows", "windows", "linux", "macos", "mac os", "steam"]),
    ("Móvil", ["android", "ios"]),
]


class ErrorWikidata(Exception):
    """Error con un mensaje pensado para enseñárselo al usuario tal cual."""


# ---------------------------------------------------------------------
# Peticiones
# ---------------------------------------------------------------------
def _pedir(parametros):
    """Hace una petición GET a la API de Wikidata y devuelve el JSON ya convertido a diccionario."""
    url = API + "?" + urllib.parse.urlencode({**parametros, "format": "json", "formatversion": 2})
    peticion = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    try:
        with urllib.request.urlopen(peticion, timeout=12) as respuesta:
            return json.loads(respuesta.read().decode("utf-8"))
    except Exception as error:
        raise ErrorWikidata("No he podido conectar con Wikidata. Comprueba tu conexión a internet "
                            "e inténtalo de nuevo en un momento.") from error


def _entidades(ids, props):
    """Fichas de varios elementos (Wikidata admite hasta 50 por petición)."""
    resultado = {}
    ids = list(dict.fromkeys(ids))
    for inicio in range(0, len(ids), 50):
        trozo = ids[inicio:inicio + 50]
        datos = _pedir({"action": "wbgetentities", "ids": "|".join(trozo), "props": props, "languages": "es|en"})
        resultado.update(datos.get("entities", {}))
    return resultado


# ---------------------------------------------------------------------
# Lectura de una ficha de Wikidata (funciones "puras": no hacen peticiones, por eso se pueden probar)
# ---------------------------------------------------------------------
def _texto(diccionario, idiomas=("es", "en")):
    """Lee una etiqueta o descripción en español, o si no hay, en inglés."""
    for idioma in idiomas:
        valor = (diccionario or {}).get(idioma)
        if valor:
            return valor["value"] if isinstance(valor, dict) else valor
    return None


def _valores(entidad, propiedad):
    """Los valores de una propiedad, ignorando los marcados como obsoletos (rank "deprecated")."""
    valores = []
    for afirmacion in (entidad.get("claims") or {}).get(propiedad, []):
        if afirmacion.get("rank") == "deprecated":
            continue
        valor = ((afirmacion.get("mainsnak") or {}).get("datavalue") or {}).get("value")
        if valor is not None:
            valores.append(valor)
    return valores


def _ids(entidad, propiedad):
    return [v["id"] for v in _valores(entidad, propiedad) if isinstance(v, dict) and v.get("id")]


def _primera_fecha(entidad):
    """La fecha de lanzamiento más antigua (un juego puede salir en varias fechas según país o plataforma).

    Devuelve (año, 'AAAA-MM-DD' o None si solo se sabe el año).
    """
    fechas = []
    for valor in _valores(entidad, P_FECHA):
        coincide = re.match(r"([+-]?\d+)-(\d\d)-(\d\d)", str(valor.get("time", "")))
        if not coincide or valor.get("precision", 0) < 9:     # 9 = año, 10 = mes, 11 = día
            continue
        anio, mes, dia = int(coincide.group(1)), coincide.group(2), coincide.group(3)
        exacta = f"{anio:04d}-{mes}-{dia}" if valor.get("precision", 0) >= 11 else None
        fechas.append((anio, exacta or ""))
    if not fechas:
        return None, None
    anio, exacta = min(fechas)
    return anio, exacta or None


def categorias_de(nombres):
    """Traduce nombres de géneros / modos de Wikidata a tus categorías (sin repetir y en el orden de config.py)."""
    texto = " | ".join(n.lower() for n in nombres)
    encontradas = {categoria for categoria, palabras in REGLAS_CATEGORIAS if any(p in texto for p in palabras)}
    return [c for c in CATEGORIAS if c in encontradas]


def plataformas_de(nombres):
    """Traduce nombres de plataformas de Wikidata a las de tu lista."""
    encontradas = set()
    for nombre in nombres:
        nombre = nombre.lower()
        for plataforma, palabras in REGLAS_PLATAFORMAS:
            if any(p in nombre for p in palabras):
                encontradas.add(plataforma)
                break   # "Nintendo Switch 2" no debe contar también como "Nintendo Switch"
    return [p for p in PLATAFORMAS if p in encontradas]


def ficha_desde_entidad(qid, entidad, etiquetas):
    """Convierte la ficha de Wikidata en un diccionario con los campos de Playlog.

    etiquetas = {"Q123": {"es": "Nintendo Switch", "en": "Nintendo Switch"}, ...} para los elementos citados.
    """
    def nombres(propiedad):
        return [_texto(etiquetas.get(i, {})) or i for i in _ids(entidad, propiedad)]

    def nombres_todos_idiomas(propiedad):   # para clasificar se usan las dos lenguas: más fiable
        return [t for i in _ids(entidad, propiedad) for t in (etiquetas.get(i) or {}).values() if t]

    anio, fecha = _primera_fecha(entidad)
    desarrolladoras, distribuidoras = nombres(P_DESARROLLA), nombres(P_DISTRIBUYE)
    plataformas_originales = nombres(P_PLATAFORMA)
    return {
        "id": qid,
        "nombre": _texto(entidad.get("labels")) or qid,
        "descripcion": _texto(entidad.get("descriptions")) or "",
        "anio": anio,
        "fecha": fecha,
        "compania": ", ".join((desarrolladoras or distribuidoras)[:2]) or None,
        "desarrolladoras": desarrolladoras,
        "distribuidoras": distribuidoras,
        "generos": nombres(P_GENERO),
        "categorias": categorias_de(nombres_todos_idiomas(P_GENERO) + nombres_todos_idiomas(P_MODO)),
        "plataformas_originales": plataformas_originales,
        "plataformas": plataformas_de(nombres_todos_idiomas(P_PLATAFORMA)),
        "url": f"https://www.wikidata.org/wiki/{qid}",
    }


def _etiquetas(entidades, propiedades):
    """Traduce a texto todos los códigos Q... citados en esas propiedades de esas fichas."""
    citados = [i for entidad in entidades.values() for p in propiedades for i in _ids(entidad, p)]
    if not citados:
        return {}
    datos = _entidades(citados, "labels")
    return {qid: {idioma: v["value"] if isinstance(v, dict) else v for idioma, v in (e.get("labels") or {}).items()}
            for qid, e in datos.items()}


# ---------------------------------------------------------------------
# Lo que usa el resto de la app
# ---------------------------------------------------------------------
_cache: dict[tuple[str, int], tuple[float, list]] = {}
_cerrojo = threading.Lock()


def buscar(texto, limite=8):
    """Como _buscar, pero recordando los resultados una semana (en memoria) para no repetir peticiones."""
    clave = (normalizar(texto), limite)
    with _cerrojo:
        guardado = _cache.get(clave)
        if guardado and time.time() - guardado[0] < DURACION_CACHE:
            return guardado[1]
    resultado = _buscar(texto, limite)
    with _cerrojo:
        if len(_cache) > 500:          # que no crezca sin fin
            _cache.clear()
        _cache[clave] = (time.time(), resultado)
    return resultado


def _buscar(texto, limite=8):
    """Busca videojuegos por nombre. Devuelve una lista de fichas (ver ficha_desde_entidad).

    Lanza ErrorWikidata si no hay conexión. Los errores no se guardan en caché: al reintentar se vuelve a probar.
    """
    texto = (texto or "").strip()
    if len(texto) < 2:
        return []
    # "haswbstatement:P31=Q7889" filtra los resultados a elementos que son "instancia de: videojuego"
    datos = _pedir({"action": "query", "list": "search", "srsearch": f"{texto} haswbstatement:P31={VIDEOJUEGO}",
                    "srlimit": limite, "srnamespace": 0})
    ids = [r["title"] for r in (datos.get("query") or {}).get("search", []) if r.get("title", "").startswith("Q")]
    if not ids:
        return []
    entidades = _entidades(ids, "labels|descriptions|claims")
    propiedades = (P_DESARROLLA, P_DISTRIBUYE, P_GENERO, P_PLATAFORMA, P_MODO)
    etiquetas = _etiquetas(entidades, propiedades)
    return [ficha_desde_entidad(qid, entidades[qid], etiquetas) for qid in ids if qid in entidades]


def mejor_coincidencia(nombre, fichas):
    """La ficha cuyo nombre coincide con el tuyo (sin tildes ni signos), o None si ninguna coincide del todo."""
    objetivo = normalizar(nombre)
    for ficha in fichas:
        if normalizar(ficha["nombre"]) == objetivo:
            return ficha
    return None


def buscar_varios(nombres, al_avanzar=None, pausa=0.3):
    """Busca muchos juegos seguidos (para completar fichas en bloque). Devuelve {nombre: lista de fichas}.

    pausa: segundos de espera entre búsquedas, por educación con un servicio gratuito.
    al_avanzar(hechos, total, nombre): función opcional para ir pintando una barra de progreso.
    """
    resultados = {}
    for n, nombre in enumerate(nombres, start=1):
        resultados[nombre] = buscar(nombre, 5)
        if al_avanzar:
            al_avanzar(n, len(nombres), nombre)
        time.sleep(pausa)
    return resultados
