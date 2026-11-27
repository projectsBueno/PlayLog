"""Rutas generales: el "arranque" de la interfaz, la sesión, Wikidata, imágenes y la conexión del móvil."""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, File, Form, Query, Request, UploadFile
from fastapi.responses import JSONResponse

from .. import NOMBRE_APP, VERSION, config
from ..nucleo import actividad, imagenes, red, seguridad, wikidata
from ..nucleo import ajustes as repo_ajustes
from ..nucleo import juegos as repo_juegos
from ..nucleo import listas as repo_listas
from ..nucleo import sagas as repo_sagas
from ..nucleo.basedatos import version_datos
from . import esquemas
from .juegos import con_color

router = APIRouter(tags=["general"])


def catalogo() -> dict:
    """Las listas fijas de la app (estados, categorías, plataformas, estilos...) que vienen de config.py."""
    return {
        "estados": config.ESTADOS,
        "categorias": config.CATEGORIAS,
        "plataformas": config.PLATAFORMAS,
        "estilos": config.ESTILOS,
        "acentos": config.ACENTOS,
        "temas": config.TEMAS,
        "tamanos_portada": config.TAMANOS_PORTADA,
        "paginas": config.PAGINAS,
        "cola_en_inicio": config.COLA_EN_INICIO,
        "limites": {"nombre": config.LARGO_NOMBRE, "notas": config.LARGO_NOTAS,
                    "anio_minimo": config.ANIO_MINIMO, "anio_maximo": config.ANIO_MAXIMO},
    }


@router.get("/arranque")
def arranque():
    """Todo lo que necesita la interfaz para dibujarse, en una sola petición."""
    sagas = repo_sagas.listar()
    for saga in sagas:
        saga["color"] = imagenes.color(saga.get("foto"))
    return {
        "app": {"nombre": NOMBRE_APP, "version": VERSION},
        "version_datos": version_datos(),
        "catalogo": catalogo(),
        "ajustes": repo_ajustes.obtener(),
        "juegos": [con_color(j) for j in repo_juegos.listar()],
        "sagas": sagas,
        "listas": repo_listas.listar(),
        "papelera": len(repo_juegos.papelera()),
        "completados_en": actividad.completados_por_juego(),
        "seguridad": {"activa": seguridad.activa()},
    }


@router.get("/version")
def version():
    """La interfaz pregunta esto cada poco: si cambia, es que algo se ha modificado (quizá desde otro aparato)."""
    return {"version": version_datos()}


# --- Sesión (solo si has puesto contraseña) ---
@router.get("/sesion")
def ver_sesion(request: Request):
    token = request.cookies.get(seguridad.NOMBRE_COOKIE)
    return {"activa": seguridad.activa(), "autenticado": seguridad.token_valido(token), "app": NOMBRE_APP}


@router.post("/sesion")
async def iniciar_sesion(datos: esquemas.Contrasena):
    if not seguridad.comprobar_contrasena(datos.contrasena):
        await asyncio.sleep(1)   # frena a quien intente probar contraseñas a lo loco
        return JSONResponse({"detalle": "Contraseña incorrecta."}, status_code=401)
    respuesta = JSONResponse({"ok": True})
    respuesta.set_cookie(seguridad.NOMBRE_COOKIE, seguridad.crear_token(), max_age=seguridad.DURACION,
                         httponly=True, samesite="lax")
    return respuesta


@router.delete("/sesion")
def cerrar_sesion():
    respuesta = JSONResponse({"ok": True})
    respuesta.delete_cookie(seguridad.NOMBRE_COOKIE)
    return respuesta


# --- Conectar el móvil ---
@router.get("/conexion")
def conexion(request: Request):
    puerto = request.url.port or (443 if request.url.scheme == "https" else 80)
    direcciones = [f"http://{ip}:{puerto}" for ip in red.direcciones_locales()]
    principal = direcciones[0] if direcciones else str(request.base_url).rstrip("/")
    return {"direcciones": direcciones, "principal": principal, "qr": red.qr_svg(principal)}


# --- Wikidata ---
@router.get("/wikidata")
def buscar_en_wikidata(q: str = Query(min_length=2, max_length=150), limite: int = Query(8, ge=1, le=20)):
    return wikidata.buscar(q, limite)


# --- Imágenes ---
@router.post("/imagenes")
async def subir_imagen(archivo: UploadFile = File(...), tipo: str = Form("portadas")):
    contenido = await archivo.read()
    ruta = await asyncio.to_thread(imagenes.guardar_bytes, contenido, tipo)
    return {"ruta": ruta, "color": await asyncio.to_thread(imagenes.color, ruta)}


@router.post("/imagenes/enlace")
async def imagen_desde_enlace(datos: esquemas.ImagenEnlace):
    ruta = await asyncio.to_thread(imagenes.descargar, datos.url, datos.tipo)
    return {"ruta": ruta, "color": await asyncio.to_thread(imagenes.color, ruta)}
