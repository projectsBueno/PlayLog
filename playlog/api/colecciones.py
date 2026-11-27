"""Rutas de la API para las sagas y las listas."""

from __future__ import annotations

from fastapi import APIRouter, Response

from ..nucleo import listas as repo_listas
from ..nucleo import sagas as repo_sagas
from . import esquemas

router = APIRouter(tags=["colecciones"])


# --- Sagas ---
@router.get("/sagas")
def listar_sagas():
    return repo_sagas.listar()


@router.post("/sagas", status_code=201)
def crear_saga(datos: esquemas.SagaEntrada):
    return repo_sagas.crear(datos.nombre, datos.foto, datos.juegos_ids)


@router.put("/sagas/{id_saga}")
def cambiar_saga(id_saga: int, datos: esquemas.SagaEntrada):
    return repo_sagas.actualizar(id_saga, datos.nombre, datos.foto, datos.juegos_ids)


@router.delete("/sagas/{id_saga}", status_code=204)
def borrar_saga(id_saga: int):
    repo_sagas.eliminar(id_saga)
    return Response(status_code=204)


# --- Listas ---
@router.get("/listas")
def listar_listas():
    return repo_listas.listar()


@router.post("/listas", status_code=201)
def crear_lista(datos: esquemas.ListaEntrada):
    return repo_listas.crear(datos.nombre, datos.descripcion, datos.juegos_ids)


@router.patch("/listas/{id_lista}")
def cambiar_lista(id_lista: int, datos: esquemas.ListaCambios):
    return repo_listas.actualizar(id_lista, datos.nombre, datos.descripcion)


@router.delete("/listas/{id_lista}", status_code=204)
def borrar_lista(id_lista: int):
    repo_listas.eliminar(id_lista)
    return Response(status_code=204)


@router.post("/listas/{id_lista}/juegos")
def anadir_a_lista(id_lista: int, datos: esquemas.Ids):
    return repo_listas.anadir_juegos(id_lista, datos.ids)


@router.delete("/listas/{id_lista}/juegos/{id_juego}")
def quitar_de_lista(id_lista: int, id_juego: int):
    return repo_listas.quitar_juego(id_lista, id_juego)


@router.put("/listas/{id_lista}/orden")
def ordenar_lista(id_lista: int, datos: esquemas.Ids):
    return repo_listas.ordenar(id_lista, datos.ids)
