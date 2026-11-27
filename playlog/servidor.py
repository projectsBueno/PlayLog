"""El servidor web: junta la API, las imágenes y la interfaz en una sola aplicación.

Cuando el navegador (del ordenador o del móvil) entra en Playlog, pasa esto:
    1. Pide la página principal "/" -> el servidor le da la interfaz (la carpeta web/).
    2. La interfaz pide los datos a /api/arranque -> el servidor los lee de SQLite y los manda en JSON.
    3. Cada vez que haces algo (completar un juego, crear una lista...), la interfaz llama a la API
       y redibuja solo lo que ha cambiado, con su animación. Nada de recargar la página entera.
"""

from __future__ import annotations

import logging
import mimetypes
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from starlette.middleware.gzip import GZipMiddleware

from . import NOMBRE_APP, VERSION, config
from .api import router as api_router
from .nucleo import basedatos, copias, imagenes, seguridad
from .nucleo.imagenes import ErrorImagen
from .nucleo.juegos import ErrorDatos, NoEncontrado
from .nucleo.wikidata import ErrorWikidata

registro = logging.getLogger("playlog")

UN_ANIO = "public, max-age=31536000, immutable"
SIN_CACHE = "no-cache"

# En Windows, Python lee los tipos de archivo del registro del sistema, y algunos programas lo
# "ensucian" (por ejemplo, dicen que un .js es texto normal). Entonces el navegador se niega a
# ejecutar la interfaz y la pantalla se queda en blanco. Aquí se fijan los tipos correctos a mano.
for _tipo, _extension in (("text/javascript", ".js"), ("text/css", ".css"), ("image/svg+xml", ".svg"),
                          ("font/woff2", ".woff2"), ("image/webp", ".webp"), ("image/png", ".png"),
                          ("application/manifest+json", ".webmanifest"), ("application/json", ".json")):
    mimetypes.add_type(_tipo, _extension)


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    """Lo que se hace al arrancar el servidor (antes de atender a nadie)."""
    basedatos.inicializar()
    try:
        copias.copia_automatica()
    except Exception as error:   # una copia fallida no debe impedir usar la app
        registro.warning("No se ha podido hacer la copia automática: %s", error)
    yield


def crear_app(contrasena: str | None = None) -> FastAPI:
    if contrasena is None:
        contrasena = config.leer_config_servidor()["contrasena"]
    seguridad.configurar(contrasena)

    app = FastAPI(title=NOMBRE_APP, version=VERSION, lifespan=ciclo_de_vida,
                  docs_url="/api/docs", redoc_url=None, openapi_url="/api/openapi.json")
    app.add_middleware(GZipMiddleware, minimum_size=1024)   # comprime las respuestas grandes (JSON, JS, CSS)

    # ---------------------------------------------------------------
    # Contraseña: si está activa, todo lo de /api y /media exige la cookie de sesión
    # ---------------------------------------------------------------
    @app.middleware("http")
    async def comprobar_sesion(request: Request, siguiente):
        ruta = request.url.path
        protegida = (ruta.startswith("/api/") and not ruta.startswith("/api/sesion")) or ruta.startswith("/media/")
        if protegida and seguridad.activa() and not seguridad.token_valido(request.cookies.get(seguridad.NOMBRE_COOKIE)):
            return JSONResponse({"detalle": "Necesitas iniciar sesión.", "codigo": "sin_sesion"}, status_code=401)
        respuesta = await siguiente(request)
        if ruta.startswith("/api/"):
            # Tras cada cambio, la interfaz se apunta la versión nueva de los datos: así sabe que
            # ese cambio lo ha hecho ella y no hace falta volver a pedirlo todo (ver /api/version).
            respuesta.headers["X-Playlog-Version"] = basedatos.version_datos()
        return respuesta

    # ---------------------------------------------------------------
    # Errores: se convierten en un JSON {"detalle": "mensaje"} que la interfaz enseña tal cual
    # ---------------------------------------------------------------
    @app.exception_handler(ErrorDatos)
    async def _error_datos(request: Request, error: ErrorDatos):
        return JSONResponse({"detalle": str(error)}, status_code=400)

    @app.exception_handler(ErrorImagen)
    async def _error_imagen(request: Request, error: ErrorImagen):
        return JSONResponse({"detalle": str(error)}, status_code=400)

    @app.exception_handler(NoEncontrado)
    async def _no_encontrado(request: Request, error: NoEncontrado):
        return JSONResponse({"detalle": str(error)}, status_code=404)

    @app.exception_handler(ErrorWikidata)
    async def _error_wikidata(request: Request, error: ErrorWikidata):
        return JSONResponse({"detalle": str(error)}, status_code=503)

    @app.exception_handler(RequestValidationError)
    async def _datos_no_validos(request: Request, error: RequestValidationError):
        primero = error.errors()[0] if error.errors() else {}
        campo = ".".join(str(p) for p in primero.get("loc", [])[1:]) or "petición"
        return JSONResponse({"detalle": f"Dato no válido en «{campo}»: {primero.get('msg', '')}"}, status_code=422)

    app.include_router(api_router)

    # ---------------------------------------------------------------
    # Imágenes guardadas (portadas, sagas, fondos) y sus miniaturas
    # ---------------------------------------------------------------
    @app.get("/media/m/{ancho}/{relativa:path}", include_in_schema=False)
    def miniatura(ancho: int, relativa: str):
        ruta = imagenes.miniatura(relativa, ancho)
        if ruta is None:
            return JSONResponse({"detalle": "Imagen no encontrada."}, status_code=404)
        return FileResponse(ruta, headers={"Cache-Control": UN_ANIO})

    @app.get("/media/{relativa:path}", include_in_schema=False)
    def imagen(relativa: str):
        ruta = imagenes.ruta_absoluta(relativa)
        if ruta is None:
            return JSONResponse({"detalle": "Imagen no encontrada."}, status_code=404)
        return FileResponse(ruta, headers={"Cache-Control": UN_ANIO})

    # ---------------------------------------------------------------
    # La interfaz (aplicación de una sola página: cualquier dirección devuelve index.html)
    # ---------------------------------------------------------------
    @app.get("/{ruta:path}", include_in_schema=False)
    def interfaz(ruta: str):
        if ruta.startswith(("api/", "media/")):
            return JSONResponse({"detalle": "No existe."}, status_code=404)
        web = config.CARPETA_WEB.resolve()
        indice = web / "index.html"
        if not indice.exists():
            return HTMLResponse(
                "<h1>Falta la interfaz</h1><p>No encuentro la carpeta <code>playlog/web</code>. "
                "Si has descargado el código fuente, entra en <code>interfaz/</code> y ejecuta "
                "<code>npm install</code> y <code>npm run build</code>.</p>", status_code=500)
        archivo = (web / ruta).resolve() if ruta else indice
        if ruta and web in archivo.parents and archivo.is_file():
            if ruta.startswith("assets/"):
                cache = UN_ANIO                    # llevan una "huella" en el nombre: nunca cambian
            elif ruta in ("sw.js", "manifest.webmanifest"):
                cache = SIN_CACHE
            else:
                cache = "public, max-age=604800"   # fuentes e iconos: una semana
            return FileResponse(archivo, headers={"Cache-Control": cache})
        return FileResponse(indice, headers={"Cache-Control": SIN_CACHE})

    return app


app = crear_app()
