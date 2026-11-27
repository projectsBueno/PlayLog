"""La API web de Playlog: todas sus rutas empiezan por /api.

Con el servidor en marcha, entra en http://localhost:8000/api/docs y verás la documentación
de cada ruta (la genera FastAPI sola) y podrás probarlas desde el navegador.
"""

from fastapi import APIRouter

from . import colecciones, datos, general, juegos

router = APIRouter(prefix="/api")
router.include_router(general.router)
router.include_router(juegos.router)
router.include_router(colecciones.router)
router.include_router(datos.router)
