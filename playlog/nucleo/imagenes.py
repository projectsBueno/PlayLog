"""Imágenes: portadas, fotos de sagas e imágenes de fondo.

- Al subir una imagen (o pegar su enlace) se endereza, se reduce si es enorme y se guarda en
  formato WEBP, que pesa mucho menos que JPG/PNG con la misma calidad.
- Las miniaturas (versiones pequeñas para la rejilla) se crean la primera vez que se piden y se
  guardan en datos/cache/. Así el móvil no descarga imágenes de 1600 píxeles para dibujar
  una portada de 160.
- También se calcula el color "dominante" de cada portada: la interfaz lo usa para teñir
  de ese color el brillo y el fondo de la ficha del juego.
"""

from __future__ import annotations

import base64
import io
import json
import threading
import urllib.request
import uuid
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

from .. import NOMBRE_APP, VERSION, config

LADO_MAXIMO = 1600
ANCHOS_MINIATURA = (160, 320, 480, 720)
TAMANO_MAXIMO = 20 * 1024 * 1024          # 20 MB
AGENTE = f"Mozilla/5.0 ({NOMBRE_APP}/{VERSION}; biblioteca personal de videojuegos)"


class ErrorImagen(ValueError):
    """Error con un mensaje pensado para enseñárselo al usuario tal cual."""


def carpeta(tipo: str) -> Path:
    if tipo not in config.CARPETAS_IMAGENES:
        raise ErrorImagen("Tipo de imagen desconocido.")
    ruta = config.CARPETA_DATOS / config.CARPETAS_IMAGENES[tipo]
    ruta.mkdir(parents=True, exist_ok=True)
    return ruta


def ruta_absoluta(relativa: str | None) -> Path | None:
    """Convierte 'portadas/abc.webp' en la ruta completa del archivo, o None si no existe.

    Comprueba que la ruta queda DENTRO de la carpeta de datos: así nadie puede pedir, por ejemplo,
    '../../Windows/system.ini' (eso se llama un ataque de "path traversal").
    """
    if not relativa:
        return None
    ruta = (config.CARPETA_DATOS / relativa.replace("\\", "/")).resolve()
    if config.CARPETA_DATOS not in ruta.parents or not ruta.is_file():
        return None
    return ruta


# ---------------------------------------------------------------------
# Guardar
# ---------------------------------------------------------------------
def guardar_bytes(contenido: bytes, tipo: str = "portadas") -> str:
    """Guarda una imagen y devuelve su ruta relativa (lo que se apunta en la base de datos)."""
    if len(contenido) > TAMANO_MAXIMO:
        raise ErrorImagen("La imagen es demasiado grande (máximo 20 MB).")
    try:
        with Image.open(io.BytesIO(contenido)) as imagen:
            imagen.load()
            imagen = ImageOps.exif_transpose(imagen)       # fotos del móvil que vienen giradas
            if getattr(imagen, "is_animated", False):
                imagen.seek(0)                              # de un GIF animado, el primer fotograma
            imagen.thumbnail((LADO_MAXIMO, LADO_MAXIMO), Image.Resampling.LANCZOS)
            transparente = imagen.mode in ("RGBA", "LA", "PA") or "transparency" in imagen.info
            imagen = imagen.convert("RGBA" if transparente else "RGB")
            nombre = f"{uuid.uuid4().hex[:16]}.webp"
            imagen.save(carpeta(tipo) / nombre, format="WEBP", quality=86, method=4)
    except (UnidentifiedImageError, OSError) as error:
        raise ErrorImagen("El archivo no parece una imagen válida (PNG, JPG, WEBP o GIF).") from error
    return f"{config.CARPETAS_IMAGENES[tipo]}/{nombre}"


def descargar(url: str, tipo: str = "portadas") -> str:
    """Descarga una imagen de internet (o lee una imagen pegada como 'data:image/...') y la guarda."""
    url = (url or "").strip()
    if url.startswith("data:image/"):
        try:
            return guardar_bytes(base64.b64decode(url.split(",", 1)[1]), tipo)
        except (IndexError, ValueError) as error:
            raise ErrorImagen("La imagen pegada no se ha podido leer.") from error
    if not url.lower().startswith(("http://", "https://")):
        raise ErrorImagen("El enlace tiene que empezar por http:// o https://")
    peticion = urllib.request.Request(url, headers={"User-Agent": AGENTE, "Accept": "image/*"})
    try:
        with urllib.request.urlopen(peticion, timeout=20) as respuesta:
            contenido = respuesta.read(TAMANO_MAXIMO + 1)
    except Exception as error:
        raise ErrorImagen("No he podido descargar la imagen. Comprueba el enlace: tiene que ser el de la "
                          "imagen en sí (clic derecho → «Copiar dirección de imagen»).") from error
    return guardar_bytes(contenido, tipo)


# ---------------------------------------------------------------------
# Miniaturas
# ---------------------------------------------------------------------
_cerrojo = threading.Lock()


def miniatura(relativa: str, ancho: int) -> Path | None:
    """Devuelve la ruta de una versión de "ancho" píxeles de la imagen (la crea si hace falta)."""
    original = ruta_absoluta(relativa)
    if original is None:
        return None
    ancho = min(ANCHOS_MINIATURA, key=lambda a: abs(a - ancho))
    destino = config.CARPETA_CACHE / str(ancho) / (Path(relativa).with_suffix(".webp"))
    if destino.exists() and destino.stat().st_mtime >= original.stat().st_mtime:
        return destino
    with _cerrojo:
        destino.parent.mkdir(parents=True, exist_ok=True)
        try:
            with Image.open(original) as imagen:
                imagen = ImageOps.exif_transpose(imagen)
                if imagen.width > ancho:
                    alto = round(imagen.height * ancho / imagen.width)
                    imagen = imagen.resize((ancho, alto), Image.Resampling.LANCZOS)
                transparente = imagen.mode in ("RGBA", "LA", "PA") or "transparency" in imagen.info
                imagen.convert("RGBA" if transparente else "RGB").save(destino, format="WEBP", quality=82, method=4)
        except (UnidentifiedImageError, OSError):
            return original
    return destino


# ---------------------------------------------------------------------
# Color dominante (para teñir la interfaz con el color de cada portada)
# ---------------------------------------------------------------------
_colores: dict[str, str | None] | None = None


def _archivo_colores() -> Path:
    return config.CARPETA_CACHE / "colores.json"


def color(relativa: str | None) -> str | None:
    """Un color representativo y "vivo" de la imagen, en formato '#RRGGBB' (o None)."""
    global _colores
    if not relativa:
        return None
    if _colores is None:
        try:
            _colores = json.loads(_archivo_colores().read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            _colores = {}
    if relativa in _colores:
        return _colores[relativa]
    original = ruta_absoluta(relativa)
    resultado = None
    if original is not None:
        try:
            with Image.open(original) as imagen:
                pequena = imagen.convert("RGB").resize((48, 48))
                # De los colores más frecuentes, el más saturado (los grises y negros no dicen nada)
                paleta = pequena.quantize(colors=8, method=Image.Quantize.MEDIANCUT)
                colores_paleta = paleta.getpalette()[:24]
                cuentas = sorted(paleta.getcolors(), reverse=True)
                mejor, mejor_puntos = None, -1.0
                for cuenta, indice in cuentas:
                    r, g, b = colores_paleta[indice * 3: indice * 3 + 3]
                    maximo, minimo = max(r, g, b), min(r, g, b)
                    saturacion = (maximo - minimo) / maximo if maximo else 0
                    puntos = cuenta * (0.25 + saturacion) * (0.4 if maximo < 50 else 1)
                    if puntos > mejor_puntos:
                        mejor, mejor_puntos = (r, g, b), puntos
                if mejor:
                    resultado = "#{:02X}{:02X}{:02X}".format(*mejor)
        except (UnidentifiedImageError, OSError):
            resultado = None
    _colores[relativa] = resultado
    try:
        config.CARPETA_CACHE.mkdir(parents=True, exist_ok=True)
        _archivo_colores().write_text(json.dumps(_colores), encoding="utf-8")
    except OSError:
        pass
    return resultado


# ---------------------------------------------------------------------
# Mantenimiento
# ---------------------------------------------------------------------
def imagenes_sin_uso(en_uso: set[str]) -> list[tuple[str, int]]:
    """Imágenes guardadas que ya no usa nada (portadas que cambiaste, juegos borrados...)."""
    sobrantes = []
    for subcarpeta in config.CARPETAS_IMAGENES.values():
        base = config.CARPETA_DATOS / subcarpeta
        if not base.exists():
            continue
        for archivo in base.iterdir():
            relativa = f"{subcarpeta}/{archivo.name}"
            if archivo.is_file() and relativa not in en_uso:
                sobrantes.append((relativa, archivo.stat().st_size))
    return sobrantes


def borrar(relativas: list[str]) -> int:
    borradas = 0
    for relativa in relativas:
        ruta = ruta_absoluta(relativa)
        if ruta is not None:
            ruta.unlink(missing_ok=True)
            borradas += 1
            for ancho in ANCHOS_MINIATURA:
                (config.CARPETA_CACHE / str(ancho) / Path(relativa).with_suffix(".webp")).unlink(missing_ok=True)
    return borradas


def tamano_carpeta(ruta: Path) -> int:
    return sum(f.stat().st_size for f in ruta.rglob("*") if f.is_file()) if ruta.exists() else 0
