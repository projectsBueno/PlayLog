"""Conexión con la base de datos SQLite y evolución de su estructura (migraciones).

SQLite guarda toda la base de datos en un único archivo (datos/playlog.db). No hace falta
instalar ningún programa: viene incluido en Python (módulo sqlite3).

Historia del esquema (el número se guarda dentro del propio archivo con PRAGMA user_version):
    v3 -> papelera (columna eliminado_en) y cola de pendientes ordenable (columna orden).
    v4 -> tabla "ajustes" con tus preferencias.
    v5 -> listas personales (tablas "listas" y "lista_juegos").
    v6 -> Playlog 4: tabla "eventos" (tu actividad), los juegos de cada saga en su propia tabla
          ("saga_juegos") y orden manual dentro de las listas (columna posicion).

Una base de datos de Playlog 3 (juegos.db) se puede restaurar sin problemas: al abrirla se
migra sola a v6, y antes de tocarla se guarda una copia de seguridad.
"""

from __future__ import annotations

import sqlite3
import threading
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from .. import config

VERSION_ESQUEMA = 6

# Columnas de cada tabla. Con ellas se crean las tablas nuevas y se añaden las columnas
# que falten en una base de datos antigua (ALTER TABLE ... ADD COLUMN).
COLUMNAS = {
    "juegos": {
        "nombre": "TEXT NOT NULL DEFAULT ''",
        "compania": "TEXT",
        "anio": "INTEGER",
        "valoracion": "REAL",
        "categoria": "TEXT",              # varias categorías separadas por comas
        "foto": "TEXT",                   # ruta relativa a la carpeta de datos
        "descripcion": "TEXT",            # tus notas / opinión
        "plataforma": "TEXT",
        "estado": "TEXT NOT NULL DEFAULT 'pendiente'",
        "favorito": "INTEGER NOT NULL DEFAULT 0",
        "creado_en": "TEXT",
        "actualizado_en": "TEXT",
        "orden": "INTEGER",               # posición en la cola de pendientes (1 = el siguiente)
        "eliminado_en": "TEXT",           # con fecha = está en la papelera
    },
    "sagas": {
        "nombre": "TEXT NOT NULL DEFAULT ''",
        "foto": "TEXT",
        "juegos_ids": "TEXT",             # (v5) ya no se usa: ahora está la tabla saga_juegos
        "creado_en": "TEXT",
        "actualizado_en": "TEXT",
    },
    "listas": {
        "nombre": "TEXT NOT NULL DEFAULT ''",
        "descripcion": "TEXT",
        "creado_en": "TEXT",
        "actualizado_en": "TEXT",
    },
}

ESQUEMA = """
CREATE TABLE IF NOT EXISTS juegos (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS sagas (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS listas (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL DEFAULT '');

-- Relaciones "muchos a muchos": una fila por cada pareja (saga, juego) o (lista, juego)
CREATE TABLE IF NOT EXISTS saga_juegos (
    saga_id INTEGER NOT NULL,
    juego_id INTEGER NOT NULL,
    PRIMARY KEY (saga_id, juego_id)
);
CREATE TABLE IF NOT EXISTS lista_juegos (
    lista_id INTEGER NOT NULL,
    juego_id INTEGER NOT NULL,
    anadido_en TEXT,
    PRIMARY KEY (lista_id, juego_id)
);

CREATE TABLE IF NOT EXISTS ajustes (clave TEXT PRIMARY KEY, valor TEXT);

-- Tu actividad: cada cosa que pasa con un juego (añadido, empezado, completado...) con su fecha
CREATE TABLE IF NOT EXISTS eventos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    juego_id INTEGER,
    tipo TEXT NOT NULL,
    datos TEXT,
    creado_en TEXT NOT NULL
);
"""

INDICES = """
CREATE INDEX IF NOT EXISTS idx_juegos_estado ON juegos (estado, eliminado_en);
CREATE INDEX IF NOT EXISTS idx_juegos_orden ON juegos (orden);
CREATE INDEX IF NOT EXISTS idx_saga_juegos_juego ON saga_juegos (juego_id);
CREATE INDEX IF NOT EXISTS idx_lista_juegos_juego ON lista_juegos (juego_id);
CREATE INDEX IF NOT EXISTS idx_eventos_fecha ON eventos (creado_en);
CREATE INDEX IF NOT EXISTS idx_eventos_juego ON eventos (juego_id);
"""


# ---------------------------------------------------------------------
# Versión de los datos
# ---------------------------------------------------------------------
# Cada vez que algo cambia en la base de datos se suma 1 a este contador. La interfaz pregunta
# de vez en cuando por él (GET /api/version): si ha cambiado (por ejemplo, porque has añadido un
# juego desde el móvil), vuelve a pedir los datos. Así el ordenador y el móvil van sincronizados.
_ARRANQUE = int(time.time())
_cambios = 0
_cerrojo = threading.Lock()


def _marcar_cambio() -> None:
    global _cambios
    with _cerrojo:
        _cambios += 1


def version_datos() -> str:
    return f"{_ARRANQUE}-{_cambios}"


# ---------------------------------------------------------------------
# Conexión
# ---------------------------------------------------------------------
def ahora() -> str:
    """Fecha y hora actual en texto ('2026-11-26 18:30:05'), el formato que se guarda en la base de datos."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def abrir(ruta: Path | str | None = None) -> sqlite3.Connection:
    """Abre una conexión. Las filas se pueden leer como diccionarios: fila["nombre"]."""
    conn = sqlite3.connect(ruta or config.ARCHIVO_BD, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def conexion():
    """Abre la base de datos, guarda los cambios al terminar (o los deshace si hay un error) y la cierra.

    Se usa así:
        with conexion() as conn:
            conn.execute("UPDATE juegos SET ...")
    Todo lo que se haga dentro del "with" es una transacción: o se guarda entero o no se guarda nada.
    """
    conn = abrir()
    try:
        yield conn
        conn.commit()
        if conn.total_changes:
            _marcar_cambio()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _tablas(conn) -> set[str]:
    return {f["name"] for f in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}


def _columnas(conn, tabla: str) -> set[str]:
    return {f["name"] for f in conn.execute(f"PRAGMA table_info({tabla})")}


# ---------------------------------------------------------------------
# Preparar la base de datos (crear o migrar)
# ---------------------------------------------------------------------
def inicializar() -> None:
    """Deja la base de datos lista para usarse. Se llama al arrancar el servidor y tras restaurar una copia."""
    config.CARPETA_DATOS.mkdir(parents=True, exist_ok=True)
    existia = config.ARCHIVO_BD.exists()
    with conexion() as conn:
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        tablas = _tablas(conn)
    if version >= VERSION_ESQUEMA and "eventos" in tablas:
        return

    # Antes de tocar una base de datos que ya tenía datos, copia de seguridad
    if existia and "juegos" in tablas:
        from .copias import crear_copia  # import aquí para evitar una importación circular

        crear_copia(f"antes de v{VERSION_ESQUEMA}")

    with conexion() as conn:
        conn.execute("BEGIN")  # todo o nada: si un paso falla, no se aplica ninguno
        for sentencia in ESQUEMA.split(";"):
            if sentencia.strip():
                conn.execute(sentencia)

        for tabla, columnas in COLUMNAS.items():
            existentes = _columnas(conn, tabla)
            for columna, tipo in columnas.items():
                if columna not in existentes:
                    conn.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {tipo}")
        if "posicion" not in _columnas(conn, "lista_juegos"):
            conn.execute("ALTER TABLE lista_juegos ADD COLUMN posicion INTEGER")

        _migrar_datos(conn, version)

        for sentencia in INDICES.split(";"):
            if sentencia.strip():
                conn.execute(sentencia)
        conn.execute(f"PRAGMA user_version = {VERSION_ESQUEMA}")


def _migrar_datos(conn, version_anterior: int) -> None:
    """Pasa los datos de versiones antiguas al formato nuevo."""
    # v5 -> v6: los juegos de cada saga estaban en un texto "3,8,15"; ahora van en saga_juegos
    if conn.execute("SELECT COUNT(*) FROM saga_juegos").fetchone()[0] == 0:
        for saga in conn.execute("SELECT id, juegos_ids FROM sagas WHERE juegos_ids IS NOT NULL").fetchall():
            ids = [int(x) for x in str(saga["juegos_ids"]).split(",") if x.strip().isdigit()]
            conn.executemany("INSERT OR IGNORE INTO saga_juegos (saga_id, juego_id) VALUES (?, ?)",
                             [(saga["id"], i) for i in ids])

    # Listas sin orden manual: se numeran en el orden en que se añadieron los juegos
    listas = conn.execute("SELECT DISTINCT lista_id FROM lista_juegos WHERE posicion IS NULL").fetchall()
    for fila in listas:
        juegos = conn.execute(
            "SELECT juego_id FROM lista_juegos WHERE lista_id = ? ORDER BY COALESCE(posicion, 1e9), anadido_en, juego_id",
            (fila["lista_id"],),
        ).fetchall()
        for posicion, juego in enumerate(juegos, start=1):
            conn.execute("UPDATE lista_juegos SET posicion = ? WHERE lista_id = ? AND juego_id = ?",
                         (posicion, fila["lista_id"], juego["juego_id"]))

    # Estados que ya no existen (versiones muy antiguas) -> pendiente
    marcadores = ",".join("?" for _ in config.CLAVES_ESTADOS)
    conn.execute(f"UPDATE juegos SET estado = 'pendiente' WHERE estado NOT IN ({marcadores})", config.CLAVES_ESTADOS)

    # Fechas vacías (juegos muy antiguos): se les pone la de hoy para que se puedan ordenar
    marca = ahora()
    conn.execute("UPDATE juegos SET creado_en = ? WHERE creado_en IS NULL OR creado_en = ''", (marca,))
    conn.execute("UPDATE juegos SET actualizado_en = creado_en WHERE actualizado_en IS NULL OR actualizado_en = ''")
    conn.execute("UPDATE sagas SET creado_en = ? WHERE creado_en IS NULL", (marca,))
    conn.execute("UPDATE sagas SET actualizado_en = creado_en WHERE actualizado_en IS NULL")


def es_base_de_datos_valida(ruta: Path | str) -> bool:
    """¿Es un archivo SQLite de Playlog (tiene la tabla juegos con un campo nombre)?"""
    try:
        conn = abrir(ruta)
        try:
            return "nombre" in _columnas(conn, "juegos")
        finally:
            conn.close()
    except sqlite3.DatabaseError:
        return False
