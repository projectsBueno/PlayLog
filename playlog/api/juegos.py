"""Rutas de la API para los juegos, la cola, la papelera y la actividad.

Cada función con @router.get / .post / .patch / .delete es una "ventanilla": la interfaz hace una
petición HTTP a esa dirección y recibe un JSON. Por ejemplo:
    POST /api/juegos/7/completar   {"valoracion": 9, "descripcion": "Obra maestra"}
devuelve el juego 7 ya marcado como completado.

Las funciones son "def" normales (no "async def"): FastAPI las ejecuta en hilos aparte,
que es lo adecuado para código que habla con SQLite.
"""

from __future__ import annotations

from fastapi import APIRouter, Query

from ..nucleo import actividad, imagenes
from ..nucleo import juegos as repo
from . import esquemas

router = APIRouter(tags=["juegos"])


def con_color(juego: dict) -> dict:
    """Añade al juego el color dominante de su portada (para los brillos de la interfaz)."""
    juego["color"] = imagenes.color(juego.get("foto"))
    return juego


@router.get("/juegos")
def listar_juegos():
    return [con_color(j) for j in repo.listar()]


@router.post("/juegos", status_code=201)
def crear_juego(datos: esquemas.JuegoEntrada):
    return con_color(repo.crear(datos.model_dump()))


@router.get("/juegos/duplicados")
def buscar_duplicados(nombre: str, plataforma: str | None = None, excluir: int | None = None):
    return repo.duplicados(nombre, plataforma, excluir)


@router.post("/juegos/bloque")
def anadir_en_bloque(datos: esquemas.Bloque):
    resultado = repo.anadir_en_bloque(datos.nombres, datos.estado, datos.plataforma)
    resultado["anadidos"] = [con_color(j) for j in resultado["anadidos"]]
    return resultado


@router.post("/juegos/lote")
def accion_en_lote(datos: esquemas.Lote):
    return [con_color(j) for j in repo.lote(datos.ids, datos.accion, datos.valor)]


@router.get("/juegos/{id_juego}")
def ver_juego(id_juego: int):
    return con_color(repo.obtener(id_juego))


@router.patch("/juegos/{id_juego}")
def cambiar_juego(id_juego: int, cambios: esquemas.JuegoCambios):
    # exclude_unset: solo los campos que la interfaz ha enviado de verdad (así se puede poner un campo a null)
    return con_color(repo.actualizar(id_juego, cambios.model_dump(exclude_unset=True)))


@router.post("/juegos/{id_juego}/estado")
def cambiar_estado(id_juego: int, datos: esquemas.Estado):
    return con_color(repo.cambiar_estado(id_juego, datos.estado))


@router.post("/juegos/{id_juego}/completar")
def completar(id_juego: int, datos: esquemas.Completar):
    return con_color(repo.completar(id_juego, datos.valoracion, datos.descripcion))


@router.post("/juegos/{id_juego}/favorito")
def alternar_favorito(id_juego: int):
    return con_color(repo.alternar_favorito(id_juego))


@router.delete("/juegos/{id_juego}")
def a_la_papelera(id_juego: int):
    return con_color(repo.a_papelera(id_juego))


@router.post("/juegos/{id_juego}/restaurar")
def restaurar(id_juego: int):
    return con_color(repo.restaurar(id_juego))


# --- Cola de pendientes ---
@router.get("/cola")
def ver_cola():
    return [con_color(j) for j in repo.cola()]


@router.put("/cola")
def ordenar_cola(datos: esquemas.Ids):
    return [con_color(j) for j in repo.ordenar_cola(datos.ids)]


# --- Papelera ---
@router.get("/papelera")
def ver_papelera():
    return [con_color(j) for j in repo.papelera()]


@router.delete("/papelera")
def vaciar_papelera():
    return {"borrados": repo.borrar_definitivamente(None)}


@router.delete("/papelera/{id_juego}")
def borrar_del_todo(id_juego: int):
    return {"borrados": repo.borrar_definitivamente([id_juego])}


# --- Actividad ---
@router.get("/actividad")
def ver_actividad(limite: int = Query(60, ge=1, le=500), antes_de: int | None = None, juego: int | None = None):
    return actividad.listar(limite, antes_de, juego)


@router.get("/actividad/resumen")
def resumen_actividad(meses: int = Query(12, ge=1, le=60)):
    return actividad.resumen(meses)
