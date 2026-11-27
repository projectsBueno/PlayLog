"""Forma de los datos que llegan a la API.

Pydantic comprueba automáticamente cada petición: si falta el nombre, si el año no es un número,
etc., FastAPI responde con un error antes de que el dato llegue a la base de datos.
Cada clase es como un "formulario" que describe qué campos se esperan y de qué tipo.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from .. import config


class JuegoEntrada(BaseModel):
    nombre: str = Field(min_length=1, max_length=config.LARGO_NOMBRE)
    estado: str = "pendiente"
    plataforma: str | None = None
    compania: str | None = None
    anio: int | None = None
    categorias: list[str] = []
    valoracion: float | None = Field(default=None, ge=0, le=10)
    favorito: bool = False
    descripcion: str | None = Field(default=None, max_length=config.LARGO_NOTAS)
    foto: str | None = None


class JuegoCambios(BaseModel):
    """Igual que JuegoEntrada, pero todo es opcional: solo se cambia lo que se envíe."""
    nombre: str | None = Field(default=None, min_length=1, max_length=config.LARGO_NOMBRE)
    estado: str | None = None
    plataforma: str | None = None
    compania: str | None = None
    anio: int | None = None
    categorias: list[str] | None = None
    valoracion: float | None = Field(default=None, ge=0, le=10)
    favorito: bool | None = None
    descripcion: str | None = Field(default=None, max_length=config.LARGO_NOTAS)
    foto: str | None = None


class Estado(BaseModel):
    estado: str


class Completar(BaseModel):
    valoracion: float | None = Field(default=None, ge=0, le=10)
    descripcion: str | None = Field(default=None, max_length=config.LARGO_NOTAS)


class Ids(BaseModel):
    ids: list[int]


class Lote(BaseModel):
    ids: list[int]
    accion: str
    valor: Any = None


class Bloque(BaseModel):
    nombres: list[str] = Field(min_length=1, max_length=500)
    estado: str = "pendiente"
    plataforma: str | None = None


class SagaEntrada(BaseModel):
    nombre: str = Field(min_length=1, max_length=120)
    foto: str | None = None
    juegos_ids: list[int] = []


class ListaEntrada(BaseModel):
    nombre: str = Field(min_length=1, max_length=80)
    descripcion: str | None = Field(default=None, max_length=300)
    juegos_ids: list[int] = []


class ListaCambios(BaseModel):
    nombre: str = Field(min_length=1, max_length=80)
    descripcion: str | None = Field(default=None, max_length=300)


class ImagenEnlace(BaseModel):
    url: str
    tipo: str = "portadas"


class Contrasena(BaseModel):
    contrasena: str


class Etiqueta(BaseModel):
    etiqueta: str = "manual"
