"""Sagas: grupos de juegos de la misma serie (The Legend of Zelda, Dark Souls...).

Una saga tiene un nombre, una imagen opcional y sus juegos. Los juegos se ordenan solos
por año de lanzamiento (eso lo hace la interfaz), y con eso Playlog sabe cuál es "el siguiente"
que te toca: el primero que aún no has terminado.
"""

from __future__ import annotations

from .basedatos import ahora, conexion
from .juegos import ErrorDatos, NoEncontrado
from .texto import limpio


def _ids(conn, id_saga: int) -> list[int]:
    return [f["juego_id"] for f in conn.execute(
        "SELECT juego_id FROM saga_juegos WHERE saga_id = ? ORDER BY rowid", (id_saga,))]


def _saga(conn, fila) -> dict:
    saga = {k: fila[k] for k in ("id", "nombre", "foto", "creado_en", "actualizado_en")}
    saga["juegos_ids"] = _ids(conn, fila["id"])
    return saga


def listar() -> list[dict]:
    with conexion() as conn:
        filas = conn.execute("SELECT * FROM sagas ORDER BY nombre COLLATE NOCASE").fetchall()
        return [_saga(conn, f) for f in filas]


def obtener(id_saga: int) -> dict:
    with conexion() as conn:
        fila = conn.execute("SELECT * FROM sagas WHERE id = ?", (id_saga,)).fetchone()
        if fila is None:
            raise NoEncontrado("Esa saga ya no existe.")
        return _saga(conn, fila)


def _guardar_juegos(conn, id_saga: int, juegos_ids: list[int]) -> None:
    conn.execute("DELETE FROM saga_juegos WHERE saga_id = ?", (id_saga,))
    existentes = {f["id"] for f in conn.execute("SELECT id FROM juegos")}
    conn.executemany("INSERT OR IGNORE INTO saga_juegos (saga_id, juego_id) VALUES (?, ?)",
                     [(id_saga, i) for i in dict.fromkeys(juegos_ids) if i in existentes])


def crear(nombre: str, foto: str | None = None, juegos_ids: list[int] | None = None) -> dict:
    nombre = limpio(nombre, 120)
    if not nombre:
        raise ErrorDatos("Ponle un nombre a la saga.")
    marca = ahora()
    with conexion() as conn:
        id_saga = conn.execute("INSERT INTO sagas (nombre, foto, creado_en, actualizado_en) VALUES (?, ?, ?, ?)",
                               (nombre, limpio(foto, 300), marca, marca)).lastrowid
        _guardar_juegos(conn, id_saga, juegos_ids or [])
    return obtener(id_saga)


def actualizar(id_saga: int, nombre: str, foto: str | None, juegos_ids: list[int]) -> dict:
    nombre = limpio(nombre, 120)
    if not nombre:
        raise ErrorDatos("Ponle un nombre a la saga.")
    with conexion() as conn:
        if conn.execute("SELECT 1 FROM sagas WHERE id = ?", (id_saga,)).fetchone() is None:
            raise NoEncontrado("Esa saga ya no existe.")
        conn.execute("UPDATE sagas SET nombre = ?, foto = ?, actualizado_en = ? WHERE id = ?",
                     (nombre, limpio(foto, 300), ahora(), id_saga))
        _guardar_juegos(conn, id_saga, juegos_ids)
    return obtener(id_saga)


def eliminar(id_saga: int) -> None:
    """Borra la saga. Sus juegos siguen en tu biblioteca."""
    with conexion() as conn:
        conn.execute("DELETE FROM saga_juegos WHERE saga_id = ?", (id_saga,))
        conn.execute("DELETE FROM sagas WHERE id = ?", (id_saga,))
