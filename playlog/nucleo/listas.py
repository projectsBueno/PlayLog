"""Listas personales: colecciones que tú decides ("Platinos", "Para jugar en pareja"...).

A diferencia de las sagas, el orden de los juegos de una lista lo eliges tú (columna "posicion"
de la tabla lista_juegos), y un mismo juego puede estar en todas las listas que quieras.
"""

from __future__ import annotations

from . import actividad
from .basedatos import ahora, conexion
from .juegos import ErrorDatos, NoEncontrado
from .texto import limpio, normalizar


def _ids(conn, id_lista: int) -> list[int]:
    return [f["juego_id"] for f in conn.execute(
        "SELECT juego_id FROM lista_juegos WHERE lista_id = ? ORDER BY posicion IS NULL, posicion, anadido_en",
        (id_lista,))]


def _lista(conn, fila) -> dict:
    lista = {k: fila[k] for k in ("id", "nombre", "descripcion", "creado_en", "actualizado_en")}
    lista["juegos_ids"] = _ids(conn, fila["id"])
    return lista


def listar() -> list[dict]:
    with conexion() as conn:
        filas = conn.execute("SELECT * FROM listas ORDER BY actualizado_en DESC, id DESC").fetchall()
        return [_lista(conn, f) for f in filas]


def obtener(id_lista: int) -> dict:
    with conexion() as conn:
        fila = conn.execute("SELECT * FROM listas WHERE id = ?", (id_lista,)).fetchone()
        if fila is None:
            raise NoEncontrado("Esa lista ya no existe.")
        return _lista(conn, fila)


def _comprobar_nombre(conn, nombre: str | None, excluir: int | None = None) -> str:
    nombre = limpio(nombre, 80)
    if not nombre:
        raise ErrorDatos("Ponle un nombre a la lista.")
    for fila in conn.execute("SELECT id, nombre FROM listas"):
        if fila["id"] != excluir and normalizar(fila["nombre"]) == normalizar(nombre):
            raise ErrorDatos(f"Ya tienes una lista que se llama «{fila['nombre']}».")
    return nombre


def _tocar(conn, id_lista: int) -> None:
    conn.execute("UPDATE listas SET actualizado_en = ? WHERE id = ?", (ahora(), id_lista))


def _anadir(conn, id_lista: int, juegos_ids: list[int]) -> int:
    nombre_lista = conn.execute("SELECT nombre FROM listas WHERE id = ?", (id_lista,)).fetchone()["nombre"]
    actuales = set(_ids(conn, id_lista))
    ultima = conn.execute("SELECT COALESCE(MAX(posicion), 0) FROM lista_juegos WHERE lista_id = ?",
                          (id_lista,)).fetchone()[0]
    anadidos = 0
    for id_juego in dict.fromkeys(juegos_ids):
        if id_juego in actuales:
            continue
        juego = conn.execute("SELECT nombre FROM juegos WHERE id = ?", (id_juego,)).fetchone()
        if juego is None:
            continue
        ultima += 1
        conn.execute("INSERT INTO lista_juegos (lista_id, juego_id, anadido_en, posicion) VALUES (?, ?, ?, ?)",
                     (id_lista, id_juego, ahora(), ultima))
        actividad.registrar(conn, id_juego, "lista", juego["nombre"], lista=nombre_lista)
        anadidos += 1
    return anadidos


def crear(nombre: str, descripcion: str | None = None, juegos_ids: list[int] | None = None) -> dict:
    marca = ahora()
    with conexion() as conn:
        nombre = _comprobar_nombre(conn, nombre)
        id_lista = conn.execute(
            "INSERT INTO listas (nombre, descripcion, creado_en, actualizado_en) VALUES (?, ?, ?, ?)",
            (nombre, limpio(descripcion, 300), marca, marca)).lastrowid
        _anadir(conn, id_lista, juegos_ids or [])
    return obtener(id_lista)


def actualizar(id_lista: int, nombre: str, descripcion: str | None) -> dict:
    with conexion() as conn:
        if conn.execute("SELECT 1 FROM listas WHERE id = ?", (id_lista,)).fetchone() is None:
            raise NoEncontrado("Esa lista ya no existe.")
        nombre = _comprobar_nombre(conn, nombre, excluir=id_lista)
        conn.execute("UPDATE listas SET nombre = ?, descripcion = ?, actualizado_en = ? WHERE id = ?",
                     (nombre, limpio(descripcion, 300), ahora(), id_lista))
    return obtener(id_lista)


def anadir_juegos(id_lista: int, juegos_ids: list[int]) -> dict:
    with conexion() as conn:
        if conn.execute("SELECT 1 FROM listas WHERE id = ?", (id_lista,)).fetchone() is None:
            raise NoEncontrado("Esa lista ya no existe.")
        if _anadir(conn, id_lista, juegos_ids):
            _tocar(conn, id_lista)
    return obtener(id_lista)


def quitar_juego(id_lista: int, id_juego: int) -> dict:
    with conexion() as conn:
        conn.execute("DELETE FROM lista_juegos WHERE lista_id = ? AND juego_id = ?", (id_lista, id_juego))
        _tocar(conn, id_lista)
    return obtener(id_lista)


def ordenar(id_lista: int, juegos_ids: list[int]) -> dict:
    """Guarda el orden que hayas elegido arrastrando los juegos."""
    with conexion() as conn:
        actuales = _ids(conn, id_lista)
        nuevos = [i for i in dict.fromkeys(juegos_ids) if i in set(actuales)]
        nuevos += [i for i in actuales if i not in set(nuevos)]
        conn.executemany("UPDATE lista_juegos SET posicion = ? WHERE lista_id = ? AND juego_id = ?",
                         [(n, id_lista, i) for n, i in enumerate(nuevos, start=1)])
        _tocar(conn, id_lista)
    return obtener(id_lista)


def eliminar(id_lista: int) -> None:
    """Borra la lista. Sus juegos siguen en tu biblioteca."""
    with conexion() as conn:
        conn.execute("DELETE FROM lista_juegos WHERE lista_id = ?", (id_lista,))
        conn.execute("DELETE FROM listas WHERE id = ?", (id_lista,))
