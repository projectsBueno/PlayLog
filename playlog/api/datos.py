"""Rutas de la API para tus ajustes y tus datos: exportar, importar, copias de seguridad y mantenimiento."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import FileResponse, Response

from .. import config
from ..nucleo import ajustes as repo_ajustes
from ..nucleo import copias, imagenes, intercambio
from ..nucleo import juegos as repo_juegos
from ..nucleo import listas as repo_listas
from ..nucleo import sagas as repo_sagas
from ..nucleo.juegos import ErrorDatos
from . import esquemas

router = APIRouter(tags=["datos"])

TAMANO_MAXIMO_SUBIDA = 500 * 1024 * 1024   # 500 MB (una copia completa con muchas portadas)


def _descarga(contenido: bytes, nombre: str, tipo: str) -> Response:
    return Response(contenido, media_type=tipo, headers={"Content-Disposition": f'attachment; filename="{nombre}"'})


def _hoy() -> str:
    return datetime.now().strftime("%Y-%m-%d")


async def _leer(archivo: UploadFile) -> bytes:
    contenido = await archivo.read()
    if len(contenido) > TAMANO_MAXIMO_SUBIDA:
        raise ErrorDatos("El archivo es demasiado grande.")
    return contenido


# --- Ajustes ---
@router.get("/ajustes")
def ver_ajustes():
    return repo_ajustes.obtener()


@router.patch("/ajustes")
def cambiar_ajustes(cambios: dict):
    return repo_ajustes.guardar(cambios)


@router.post("/ajustes/restablecer")
def restablecer_ajustes():
    return repo_ajustes.restablecer()


# --- Exportar ---
@router.get("/exportar/csv")
def exportar_csv():
    return _descarga(intercambio.exportar_csv(repo_juegos.listar()), f"playlog_{_hoy()}.csv", "text/csv; charset=utf-8")


@router.get("/exportar/json")
def exportar_json():
    contenido = intercambio.exportar_json(repo_juegos.listar(), repo_sagas.listar(), repo_listas.listar())
    return _descarga(contenido, f"playlog_{_hoy()}.json", "application/json")


# --- Importar (dos pasos: primero se analiza el archivo, luego se importa) ---
@router.post("/importar/analizar")
async def analizar_importacion(archivo: UploadFile = File(...)):
    datos = intercambio.leer(archivo.filename or "", await _leer(archivo))
    return intercambio.analizar(datos)


@router.post("/importar")
async def importar(archivo: UploadFile = File(...), saltar_repetidos: bool = Form(True)):
    datos = intercambio.leer(archivo.filename or "", await _leer(archivo))
    return intercambio.importar(datos, saltar_repetidos)


# --- Copias de seguridad ---
@router.get("/copias")
def listar_copias():
    return copias.listar_copias()


@router.post("/copias")
def crear_copia(datos: esquemas.Etiqueta | None = None):
    ruta = copias.crear_copia((datos.etiqueta if datos else "manual") or "manual")
    return next(c for c in copias.listar_copias() if c["nombre"] == ruta.name)


@router.get("/copias/completa")
def copia_completa():
    return _descarga(copias.copia_completa(), f"playlog_copia_completa_{_hoy()}.zip", "application/zip")


@router.post("/copias/restaurar")
async def restaurar_desde_archivo(archivo: UploadFile = File(...)):
    return copias.restaurar_desde_archivo(archivo.filename or "copia.db", await _leer(archivo))


@router.get("/copias/{nombre}")
def descargar_copia(nombre: str):
    ruta = copias.ruta_copia(nombre)
    return FileResponse(ruta, filename=ruta.name, media_type="application/octet-stream")


@router.delete("/copias/{nombre}", status_code=204)
def borrar_copia(nombre: str):
    copias.borrar_copia(nombre)
    return Response(status_code=204)


@router.post("/copias/{nombre}/restaurar")
def restaurar_copia(nombre: str):
    copias.restaurar(copias.ruta_copia(nombre))
    return {"ok": True}


# --- Mantenimiento ---
@router.get("/mantenimiento")
def ver_mantenimiento():
    sobrantes = imagenes.imagenes_sin_uso(repo_juegos.fotos_en_uso())
    tamano_imagenes = sum(imagenes.tamano_carpeta(config.CARPETA_DATOS / c) for c in config.CARPETAS_IMAGENES.values())
    return {
        "carpeta_datos": str(config.CARPETA_DATOS),
        "tamano_bd": config.ARCHIVO_BD.stat().st_size if config.ARCHIVO_BD.exists() else 0,
        "tamano_imagenes": tamano_imagenes,
        "tamano_cache": imagenes.tamano_carpeta(config.CARPETA_CACHE),
        "tamano_copias": imagenes.tamano_carpeta(config.CARPETA_COPIAS),
        "sobrantes": len(sobrantes),
        "tamano_sobrantes": sum(t for _, t in sobrantes),
    }


@router.post("/mantenimiento/limpiar")
def limpiar_imagenes():
    sobrantes = imagenes.imagenes_sin_uso(repo_juegos.fotos_en_uso())
    borradas = imagenes.borrar([r for r, _ in sobrantes])
    return {"borradas": borradas, "liberado": sum(t for _, t in sobrantes)}
