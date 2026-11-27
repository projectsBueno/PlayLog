"""Exportar e importar tu biblioteca (CSV para Excel, JSON para copias completas).

CSV: una fila por juego. Lo abre Excel (o Google Sheets) y lo puedes editar allí.
JSON: un archivo con juegos, sagas y listas. Las sagas y listas guardan los NOMBRES de sus
juegos (no los números de id), así se pueden importar en otra biblioteca distinta.
"""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime

from .. import NOMBRE_APP, VERSION, config
from . import juegos as repo_juegos
from . import listas as repo_listas
from . import sagas as repo_sagas
from .juegos import ErrorDatos
from .texto import normalizar

COLUMNAS_CSV = ["nombre", "estado", "plataforma", "compania", "anio", "categoria", "valoracion", "favorito", "descripcion"]

# Nombres alternativos de las columnas que se aceptan al importar (por si el CSV viene de otro sitio)
SINONIMOS = {
    "name": "nombre", "juego": "nombre", "titulo": "nombre", "título": "nombre", "title": "nombre",
    "status": "estado", "platform": "plataforma", "consola": "plataforma",
    "compañía": "compania", "company": "compania", "developer": "compania", "desarrolladora": "compania",
    "año": "anio", "year": "anio", "categorias": "categoria", "categorías": "categoria", "genero": "categoria",
    "género": "categoria", "genre": "categoria", "nota": "valoracion", "valoración": "valoracion",
    "rating": "valoracion", "favorite": "favorito", "notas": "descripcion", "opinion": "descripcion",
    "opinión": "descripcion", "notes": "descripcion",
}


def exportar_csv(lista: list[dict]) -> bytes:
    salida = io.StringIO()
    escritor = csv.DictWriter(salida, fieldnames=COLUMNAS_CSV, extrasaction="ignore")
    escritor.writeheader()
    for juego in lista:
        fila = {c: juego.get(c) for c in COLUMNAS_CSV}
        fila["categoria"] = ", ".join(juego.get("categorias") or [])
        fila["favorito"] = 1 if juego.get("favorito") else 0
        escritor.writerow(fila)
    # "utf-8-sig" añade una marca al principio para que Excel lea bien las tildes
    return salida.getvalue().encode("utf-8-sig")


def exportar_json(lista: list[dict], sagas: list[dict], listas: list[dict]) -> bytes:
    nombres = {j["id"]: j["nombre"] for j in lista}
    datos = {
        "app": NOMBRE_APP,
        "version": VERSION,
        "exportado_en": datetime.now().isoformat(timespec="seconds"),
        "juegos": [{k: j.get(k) for k in ("nombre", "estado", "plataforma", "compania", "anio", "categorias",
                                         "valoracion", "favorito", "descripcion", "creado_en")} for j in lista],
        "sagas": [{"nombre": s["nombre"], "juegos": [nombres[i] for i in s["juegos_ids"] if i in nombres]} for s in sagas],
        "listas": [{"nombre": l["nombre"], "descripcion": l.get("descripcion"),
                    "juegos": [nombres[i] for i in l["juegos_ids"] if i in nombres]} for l in listas],
    }
    return json.dumps(datos, ensure_ascii=False, indent=2).encode("utf-8")


# ---------------------------------------------------------------------
# Leer archivos
# ---------------------------------------------------------------------
def _estado(texto) -> str:
    texto = normalizar(str(texto or ""))
    for clave, info in config.ESTADOS.items():
        if texto in (clave, normalizar(info["nombre"]), normalizar(info["plural"])):
            return clave
    return "pendiente"


def _si(valor) -> bool:
    return normalizar(str(valor or "")) in ("1", "si", "s", "x", "true", "yes", "verdadero", "favorito")


def _juego_de_fila(fila: dict) -> dict | None:
    nombre = (fila.get("nombre") or "").strip()
    if not nombre:
        return None
    categorias = fila.get("categoria") or fila.get("categorias") or ""
    if isinstance(categorias, str):
        categorias = [c.strip() for c in categorias.replace(";", ",").split(",") if c.strip()]
    juego = {
        "nombre": nombre,
        "estado": _estado(fila.get("estado")),
        "plataforma": (fila.get("plataforma") or "").strip() or None,
        "compania": (fila.get("compania") or "").strip() or None,
        "anio": fila.get("anio"),
        "categorias": categorias,
        "valoracion": fila.get("valoracion"),
        "favorito": fila.get("favorito") if isinstance(fila.get("favorito"), bool) else _si(fila.get("favorito")),
        "descripcion": (fila.get("descripcion") or "").strip() or None,
    }
    # Un año o una nota que no se entienden se quedan vacíos en vez de impedir la importación
    for campo in ("anio", "valoracion"):
        try:
            repo_juegos._valores({campo: juego[campo]}, parcial=True)
        except ErrorDatos:
            juego[campo] = None
    return juego


def leer_csv(contenido: bytes) -> list[dict]:
    try:
        texto = contenido.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = contenido.decode("latin-1")   # CSV guardados por Excel en Windows
    try:
        dialecto = csv.Sniffer().sniff(texto[:4096], delimiters=",;\t")
    except csv.Error:
        dialecto = csv.excel
    lector = csv.DictReader(io.StringIO(texto), dialect=dialecto)
    juegos = []
    for fila in lector:
        normalizada = {}
        for clave, valor in fila.items():
            if clave is None:
                continue
            clave = clave.strip().lower()
            normalizada[SINONIMOS.get(clave, clave)] = valor
        juego = _juego_de_fila(normalizada)
        if juego:
            juegos.append(juego)
    if not juegos:
        raise ErrorDatos("No he encontrado juegos en el archivo. Comprueba que tiene una columna «nombre».")
    return juegos


def leer_json(contenido: bytes) -> dict:
    try:
        datos = json.loads(contenido.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ErrorDatos("El archivo JSON no se puede leer.") from error
    if isinstance(datos, list):
        datos = {"juegos": datos}
    juegos = [j for j in (_juego_de_fila(f) for f in datos.get("juegos") or [] if isinstance(f, dict)) if j]
    if not juegos:
        raise ErrorDatos("No he encontrado juegos en el archivo.")
    return {"juegos": juegos, "sagas": datos.get("sagas") or [], "listas": datos.get("listas") or []}


def leer(nombre_archivo: str, contenido: bytes) -> dict:
    """Lee un CSV o un JSON y devuelve {"juegos": [...], "sagas": [...], "listas": [...]}."""
    if nombre_archivo.lower().endswith(".json"):
        return leer_json(contenido)
    return {"juegos": leer_csv(contenido), "sagas": [], "listas": []}


# ---------------------------------------------------------------------
# Importar
# ---------------------------------------------------------------------
def analizar(datos: dict) -> dict:
    """Vista previa antes de importar: cuántos juegos son nuevos y cuántos ya los tienes."""
    existentes = {(normalizar(j["nombre"]), j.get("plataforma")) for j in repo_juegos.listar()}
    repetidos = [j["nombre"] for j in datos["juegos"] if (normalizar(j["nombre"]), j.get("plataforma")) in existentes]
    return {
        "total": len(datos["juegos"]),
        "repetidos": len(repetidos),
        "ejemplos_repetidos": repetidos[:5],
        "sagas": len(datos["sagas"]),
        "listas": len(datos["listas"]),
        "muestra": datos["juegos"][:8],
    }


def importar(datos: dict, saltar_repetidos: bool = True) -> dict:
    existentes = {(normalizar(j["nombre"]), j.get("plataforma")) for j in repo_juegos.listar()}
    anadidos = saltados = 0
    for juego in datos["juegos"]:
        clave = (normalizar(juego["nombre"]), juego.get("plataforma"))
        if saltar_repetidos and clave in existentes:
            saltados += 1
            continue
        repo_juegos.crear(juego)
        existentes.add(clave)
        anadidos += 1

    # Sagas y listas: se buscan sus juegos por nombre en tu biblioteca
    por_nombre = {}
    for juego in repo_juegos.listar():
        por_nombre.setdefault(normalizar(juego["nombre"]), juego["id"])
    sagas_creadas = listas_creadas = 0
    nombres_sagas = {normalizar(s["nombre"]) for s in repo_sagas.listar()}
    for saga in datos.get("sagas") or []:
        if not isinstance(saga, dict) or not saga.get("nombre") or normalizar(saga["nombre"]) in nombres_sagas:
            continue
        ids = [por_nombre[normalizar(n)] for n in saga.get("juegos") or [] if normalizar(n) in por_nombre]
        repo_sagas.crear(saga["nombre"], None, ids)
        sagas_creadas += 1
    nombres_listas = {normalizar(l["nombre"]) for l in repo_listas.listar()}
    for lista in datos.get("listas") or []:
        if not isinstance(lista, dict) or not lista.get("nombre") or normalizar(lista["nombre"]) in nombres_listas:
            continue
        ids = [por_nombre[normalizar(n)] for n in lista.get("juegos") or [] if normalizar(n) in por_nombre]
        repo_listas.crear(lista["nombre"], lista.get("descripcion"), ids)
        listas_creadas += 1
    return {"anadidos": anadidos, "saltados": saltados, "sagas": sagas_creadas, "listas": listas_creadas}
