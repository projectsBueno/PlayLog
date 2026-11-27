"""Copias de seguridad.

- Cada día, al arrancar, se hace una copia automática de la base de datos (se guardan las 10 últimas).
- Antes de restaurar una copia o de migrar la base de datos, se hace otra por si acaso.
- La "copia completa" es un .zip con la base de datos y todas tus imágenes: es lo que tienes que
  guardar si quieres llevarte Playlog a otro ordenador.

Las copias se hacen con la función backup() de sqlite3, que copia la base de datos de forma segura
aunque la app la esté usando en ese momento (copiar el archivo a mano podría pillarla a medias).
"""

from __future__ import annotations

import io
import re
import shutil
import sqlite3
import tempfile
import zipfile
from datetime import date, datetime
from pathlib import Path

from .. import config
from .basedatos import abrir, es_base_de_datos_valida, inicializar
from .juegos import ErrorDatos


def _nombre_seguro(texto: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-") or "copia"


def crear_copia(etiqueta: str = "manual") -> Path:
    config.CARPETA_COPIAS.mkdir(parents=True, exist_ok=True)
    marca = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    destino = config.CARPETA_COPIAS / f"playlog_{marca}_{_nombre_seguro(etiqueta)}.db"
    n = 1
    while destino.exists():
        n += 1
        destino = destino.with_name(f"playlog_{marca}_{_nombre_seguro(etiqueta)}-{n}.db")
    origen, copia = abrir(), sqlite3.connect(destino)
    try:
        origen.backup(copia)
    finally:
        copia.close()
        origen.close()
    return destino


def listar_copias() -> list[dict]:
    if not config.CARPETA_COPIAS.exists():
        return []
    copias = []
    for archivo in config.CARPETA_COPIAS.glob("*.db"):
        partes = archivo.stem.split("_", 3)
        etiqueta = partes[3].replace("-", " ") if len(partes) > 3 else "copia"
        copias.append({
            "nombre": archivo.name,
            "tamano": archivo.stat().st_size,
            "fecha": datetime.fromtimestamp(archivo.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            "etiqueta": etiqueta,
            "automatica": etiqueta.startswith("automatica"),
        })
    return sorted(copias, key=lambda c: c["fecha"], reverse=True)


def copia_automatica(conservar: int = config.COPIAS_AUTOMATICAS_A_CONSERVAR) -> Path | None:
    """Hace la copia del día si aún no se ha hecho, y borra las automáticas más antiguas."""
    if not config.ARCHIVO_BD.exists():
        return None
    hoy = date.today().strftime("%Y-%m-%d")
    automaticas = sorted(config.CARPETA_COPIAS.glob("playlog_*_automatica*.db")) if config.CARPETA_COPIAS.exists() else []
    nueva = None
    if not any(a.name.startswith(f"playlog_{hoy}") for a in automaticas):
        nueva = crear_copia("automatica")
        automaticas.append(nueva)
    for vieja in sorted(automaticas)[:-conservar]:
        vieja.unlink(missing_ok=True)
    return nueva


def ruta_copia(nombre: str) -> Path:
    """La ruta de una copia por su nombre (comprobando que no se sale de la carpeta de copias)."""
    ruta = (config.CARPETA_COPIAS / Path(nombre).name).resolve()
    if not ruta.is_file() or ruta.suffix != ".db":
        raise ErrorDatos("Esa copia no existe.")
    return ruta


def borrar_copia(nombre: str) -> None:
    ruta_copia(nombre).unlink()


def restaurar(origen: Path) -> None:
    """Sustituye tu base de datos por la de "origen" (antes guarda una copia de la actual)."""
    if not es_base_de_datos_valida(origen):
        raise ErrorDatos("Ese archivo no es una base de datos de Playlog.")
    crear_copia("antes de restaurar")
    fuente, destino = sqlite3.connect(origen), abrir()
    try:
        fuente.backup(destino)
    finally:
        fuente.close()
        destino.close()
    inicializar()   # si la copia era de una versión anterior, se migra


def restaurar_desde_archivo(nombre_archivo: str, contenido: bytes) -> dict:
    """Restaura desde un archivo subido: una base de datos (.db) o una copia completa (.zip)."""
    with tempfile.TemporaryDirectory() as carpeta_temporal:
        temporal = Path(carpeta_temporal)
        if nombre_archivo.lower().endswith(".zip"):
            try:
                with zipfile.ZipFile(io.BytesIO(contenido)) as comprimido:
                    nombres = comprimido.namelist()
                    base = next((n for n in nombres if n.endswith(".db")), None)
                    if base is None:
                        raise ErrorDatos("El .zip no contiene ninguna base de datos.")
                    for nombre in nombres:
                        destino = (temporal / nombre).resolve()
                        if temporal.resolve() in destino.parents and not nombre.endswith("/"):
                            destino.parent.mkdir(parents=True, exist_ok=True)
                            destino.write_bytes(comprimido.read(nombre))
            except zipfile.BadZipFile as error:
                raise ErrorDatos("El archivo .zip está dañado.") from error
            restaurar(temporal / base)
            imagenes = 0
            for subcarpeta in config.CARPETAS_IMAGENES.values():
                carpeta_zip = temporal / subcarpeta
                if carpeta_zip.is_dir():
                    destino = config.CARPETA_DATOS / subcarpeta
                    destino.mkdir(parents=True, exist_ok=True)
                    for archivo in carpeta_zip.iterdir():
                        if archivo.is_file() and not (destino / archivo.name).exists():
                            shutil.copy2(archivo, destino / archivo.name)
                            imagenes += 1
            return {"imagenes": imagenes}
        ruta = temporal / "subida.db"
        ruta.write_bytes(contenido)
        restaurar(ruta)
        return {"imagenes": 0}


def copia_completa() -> bytes:
    """Un .zip con la base de datos (copiada de forma segura) y todas las imágenes."""
    memoria = io.BytesIO()
    with tempfile.TemporaryDirectory() as carpeta_temporal:
        instantanea = Path(carpeta_temporal) / "playlog.db"
        origen, copia = abrir(), sqlite3.connect(instantanea)
        try:
            origen.backup(copia)
        finally:
            copia.close()
            origen.close()
        with zipfile.ZipFile(memoria, "w", zipfile.ZIP_DEFLATED) as comprimido:
            comprimido.write(instantanea, "playlog.db")
            for subcarpeta in config.CARPETAS_IMAGENES.values():
                carpeta = config.CARPETA_DATOS / subcarpeta
                if carpeta.exists():
                    for archivo in carpeta.iterdir():
                        if archivo.is_file():
                            # Las imágenes ya están comprimidas: guardarlas tal cual es más rápido
                            comprimido.write(archivo, f"{subcarpeta}/{archivo.name}", compress_type=zipfile.ZIP_STORED)
    return memoria.getvalue()
