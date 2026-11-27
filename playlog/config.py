"""Ajustes generales de Playlog.

Este archivo es la "única fuente de verdad" de la aplicación: si quieres añadir una plataforma,
una categoría o un estado nuevo, solo hay que tocarlo aquí. La interfaz (el frontend) no tiene
estas listas escritas a mano: se las pide al servidor al arrancar (ver /api/arranque), así que
cualquier cambio aquí aparece solo en el móvil y en el ordenador.

También decide DÓNDE se guardan tus datos y en qué puerto escucha el servidor.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

NOMBRE_APP = "Playlog"
VERSION = "4.0.0"

# ---------------------------------------------------------------------
# Carpetas
# ---------------------------------------------------------------------
# Path (de la librería estándar pathlib) representa una ruta de archivo y funciona igual
# en Windows ("C:\\...") que en Linux o Mac ("/home/..."): por eso se usa en vez de textos.
RAIZ = Path(__file__).resolve().parent.parent          # la carpeta del proyecto
CARPETA_WEB = Path(__file__).resolve().parent / "web"   # la interfaz ya compilada



def leer_toml() -> dict:
    """Lee playlog.toml (si existe) y devuelve su contenido como diccionario."""
    archivo = RAIZ / "playlog.toml"
    if not archivo.exists():
        return {}
    try:
        import tomllib  # viene con Python 3.11 o superior

        with open(archivo, "rb") as f:
            return tomllib.load(f)
    except Exception as error:  # un archivo mal escrito no debe impedir que arranque la app
        print(f"[Playlog] No he podido leer playlog.toml: {error}")
        return {}


# Carpetas que se sincronizan con la nube. Una base de datos SQLite NO debe vivir ahí: el programa
# de sincronización copia el archivo a medio escribir, lo bloquea o crea "copias en conflicto",
# y la base de datos se puede estropear.
NUBES = ("mi unidad", "my drive", "google drive", "googledrive", "unidades compartidas", "shared drives",
         "onedrive", "dropbox", "icloud drive", "icloud", "mega")


def en_la_nube(ruta: Path) -> bool:
    return any(parte.lower() in NUBES or parte.lower().startswith("onedrive") for parte in ruta.parts)


def carpeta_local() -> Path:
    """Una carpeta de tu usuario que no se sincroniza con ninguna nube (al lado va el entorno de Python)."""
    if os.name == "nt":                                    # Windows: C:\Users\<tú>\AppData\Local\Playlog\datos
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "Playlog"
    elif sys.platform == "darwin":                         # Mac
        base = Path.home() / "Library" / "Application Support" / "Playlog"
    else:                                                  # Linux
        base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "playlog"
    return base / "datos"


def elegir_carpeta_datos() -> tuple[Path, str | None]:
    """Decide dónde se guardan tus datos. Devuelve la carpeta y, si hace falta, un aviso para la consola.

    Orden de preferencia:
      1. La variable de entorno PLAYLOG_DATOS.
      2. [datos] carpeta = "..." en playlog.toml.
      3. La carpeta "datos/" del proyecto... salvo que el proyecto esté en Google Drive, OneDrive,
         Dropbox...: entonces se usa la carpeta local del usuario (ver carpeta_local).
    """
    if os.environ.get("PLAYLOG_DATOS"):
        return Path(os.environ["PLAYLOG_DATOS"]).expanduser().resolve(), None
    elegida = (leer_toml().get("datos") or {}).get("carpeta")
    if elegida:
        return Path(str(elegida)).expanduser().resolve(), None
    junto, local = RAIZ / "datos", carpeta_local()
    if (junto / "playlog.db").exists():
        aviso = None
        if en_la_nube(RAIZ):
            aviso = ("OJO: tus datos están dentro de una carpeta que se sincroniza con la nube. Si alguna vez "
                     "ves errores de «base de datos bloqueada», mueve la carpeta datos/ fuera (lee el README).")
        return junto, aviso
    if (local / "playlog.db").exists() or en_la_nube(RAIZ):
        aviso = None
        if en_la_nube(RAIZ):
            aviso = ("El proyecto está en una carpeta que se sincroniza con la nube (Google Drive, OneDrive...). "
                     "Para no estropear tu base de datos, tus datos se guardan fuera, en tu ordenador.")
        return local, aviso
    return junto, None


# Tus datos (base de datos, portadas y copias de seguridad)
CARPETA_DATOS, AVISO_DATOS = elegir_carpeta_datos()
ARCHIVO_BD = CARPETA_DATOS / "playlog.db"
CARPETA_COPIAS = CARPETA_DATOS / "copias"
CARPETA_CACHE = CARPETA_DATOS / "cache"     # miniaturas generadas (se pueden borrar sin miedo)

# Subcarpetas de imágenes (dentro de CARPETA_DATOS). En la base de datos se guarda la ruta
# relativa, por ejemplo "portadas/3f9a1c.webp", así la carpeta de datos se puede mover entera.
CARPETAS_IMAGENES = {"portadas": "portadas", "sagas": "sagas", "fondos": "fondos"}

# ---------------------------------------------------------------------
# Servidor
# ---------------------------------------------------------------------
# Se pueden cambiar en un archivo playlog.toml junto a este proyecto (ver playlog.toml.ejemplo)
# o con variables de entorno (PLAYLOG_PUERTO, PLAYLOG_CONTRASENA).
SERVIDOR_POR_DEFECTO = {
    "host": "0.0.0.0",          # 0.0.0.0 = acepta conexiones de otros aparatos de tu red (el móvil)
    "puerto": 8000,
    "abrir_navegador": True,
    "contrasena": "",           # vacía = sin contraseña
}


def leer_config_servidor() -> dict:
    """Mezcla los valores por defecto con playlog.toml y con las variables de entorno."""
    config = dict(SERVIDOR_POR_DEFECTO)
    datos = leer_toml()
    config.update({k: v for k, v in (datos.get("servidor") or {}).items() if k in config})
    if "contrasena" in (datos.get("seguridad") or {}):
        config["contrasena"] = str(datos["seguridad"]["contrasena"] or "")
    if os.environ.get("PLAYLOG_PUERTO"):
        config["puerto"] = int(os.environ["PLAYLOG_PUERTO"])
    if os.environ.get("PLAYLOG_CONTRASENA") is not None:
        config["contrasena"] = os.environ["PLAYLOG_CONTRASENA"]
    return config


# ---------------------------------------------------------------------
# Estados de un juego
# ---------------------------------------------------------------------
# La clave (izquierda) es lo que se guarda en la base de datos: no la cambies si ya tienes juegos.
# "icono" es el nombre de un icono de la colección Lucide (https://lucide.dev/icons).
ESTADOS = {
    "jugando": {
        "nombre": "Jugando", "plural": "Jugando", "icono": "gamepad-2", "color": "#3DDBB4",
        "ayuda": "Lo que tienes ahora mismo entre manos.",
    },
    "pendiente": {
        "nombre": "Pendiente", "plural": "Pendientes", "icono": "clock", "color": "#7AA7FF",
        "ayuda": "Tu cola: lo que quieres jugar más adelante.",
    },
    "completado": {
        "nombre": "Completado", "plural": "Completados", "icono": "trophy", "color": "#FFB23F",
        "ayuda": "Terminados (con su nota, si se la pones).",
    },
    "multijugador": {
        "nombre": "Multijugador", "plural": "Multijugador", "icono": "users", "color": "#FF5D8F",
        "ayuda": "Juegos sin final que juegas o has jugado online: Overwatch, Rocket League...",
    },
    "retro": {
        "nombre": "Retro", "plural": "Retro", "icono": "joystick", "color": "#B79CFF",
        "ayuda": "Lo que juegas en la NES y otras consolas antiguas.",
    },
    "abandonado": {
        "nombre": "Abandonado", "plural": "Abandonados", "icono": "ban", "color": "#8C86A6",
        "ayuda": "Los que dejaste a medias.",
    },
}
CLAVES_ESTADOS = tuple(ESTADOS)

CATEGORIAS = [
    "Acción", "Aventura", "RPG", "Estrategia", "Deportes", "Plataformas", "Indie", "Shooter", "Fighting",
    "Puzle", "Carreras", "Simulación", "Terror", "Metroidvania", "Roguelike", "Cooperativo", "Otros",
]

PLATAFORMAS = [
    "PC",
    "PlayStation 5", "PlayStation 4", "PlayStation 3", "PSP",
    "Xbox Series X/S", "Xbox One",
    "Nintendo Switch 2", "Nintendo Switch", "Game Boy Advance",
    "Móvil", "Otra",
]

# Límites de los datos (se comprueban en el servidor; la interfaz también los respeta)
LARGO_NOMBRE = 150
LARGO_NOTAS = 5000
ANIO_MINIMO, ANIO_MAXIMO = 1950, 2100

# Cuántos pendientes se ven en Inicio (el resto, en Biblioteca)
COLA_EN_INICIO = 8

# ---------------------------------------------------------------------
# Copias de seguridad automáticas
# ---------------------------------------------------------------------
COPIAS_AUTOMATICAS_A_CONSERVAR = 10   # al arrancar se hace una al día; las más antiguas se borran

# ---------------------------------------------------------------------
# Personalización
# ---------------------------------------------------------------------
# Los colores exactos de cada estilo viven en la interfaz (interfaz/src/estilos/), que es
# donde se dibuja todo. Aquí están sus nombres, para validar lo que llega y para los menús.
ESTILOS = {
    "moderno": {"nombre": "Moderno", "oscuro": "Noche violeta con brillos de color.",
                "claro": "Limpio y luminoso."},
    "medieval": {"nombre": "Medieval", "oscuro": "Salón del rey: oro viejo a la luz de las velas.",
                 "claro": "Manuscrito en pergamino con sellos de lacre."},
    "galactico": {"nombre": "Galáctico", "oscuro": "Puente de mando entre las estrellas, con hologramas.",
                  "claro": "Estación orbital de paneles blancos y señales naranjas."},
    "cyberpunk": {"nombre": "Cyberpunk", "oscuro": "Ciudad de neón: amarillo ácido, cian y magenta.",
                  "claro": "Oficinas blancas de una megacorporación."},
    "arcade": {"nombre": "Arcade", "oscuro": "Salón recreativo de 8 bits.",
               "claro": "El manual de instrucciones de una consola antigua."},
    "synthwave": {"nombre": "Synthwave", "oscuro": "Atardecer de neón de los 80.",
                  "claro": "Colores pastel de Miami."},
}

# Colores de acento (solo para el estilo Moderno: los demás traen el suyo)
ACENTOS = {
    "ambar": {"nombre": "Ámbar", "color": "#FFB23F"},
    "menta": {"nombre": "Menta", "color": "#3DDBB4"},
    "azul": {"nombre": "Azul", "color": "#7AA7FF"},
    "rosa": {"nombre": "Rosa", "color": "#FF5D8F"},
    "violeta": {"nombre": "Violeta", "color": "#B79CFF"},
}

TEMAS = {"oscuro": "Oscuro", "claro": "Claro", "sistema": "Como el dispositivo"}

TAMANOS_PORTADA = {"pequeno": "Pequeñas", "normal": "Normales", "grande": "Grandes"}

PAGINAS = {
    "inicio": "Inicio", "biblioteca": "Biblioteca", "sagas": "Sagas", "listas": "Listas",
    "estadisticas": "Estadísticas", "datos": "Datos",
}

# Valores con los que arranca la app. Lo que cambies se guarda en la base de datos (tabla "ajustes"),
# así se mantiene al cerrar la app y es igual en el móvil y en el ordenador.
AJUSTES_POR_DEFECTO = {
    "estilo": "moderno",
    "tema": "oscuro",
    "acento": "ambar",
    "fondo_imagen": None,          # ruta de la imagen de fondo (None = sin imagen)
    "fondo_oscurecer": 70,         # % de capa sobre la imagen, para que se lea bien el texto
    "fondo_desenfoque": 0,         # px de desenfoque de la imagen
    "inicio_marcador": True,       # Inicio: franja de cifras
    "inicio_cola": True,           # Inicio: Tu cola
    "inicio_completados": True,    # Inicio: Últimos completados
    "inicio_actividad": True,      # Inicio: actividad reciente
    "tamano_portadas": "normal",
    "animaciones": True,           # transiciones y efectos (si no, todo instantáneo)
    "pagina_inicial": "inicio",
    "reto_anual": 0,               # juegos que te propones completar este año (0 = sin reto)
}
