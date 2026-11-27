"""Tu actividad: un diario automático de lo que pasa con cada juego.

Cada vez que añades un juego, lo empiezas, lo terminas, lo abandonas o lo marcas como favorito,
se guarda un "evento" con la fecha. No tienes que apuntar nada a mano: con eso la app puede
enseñarte tu historial y estadísticas como "juegos completados por mes".

Tipos de evento:
    anadido     datos: {estado}
    estado      datos: {de, a, valoracion?}      (cambio de estado; "a" = "completado" si lo terminaste)
    favorito    datos: {valor}
    papelera    datos: {}
    restaurado  datos: {}
    lista       datos: {lista}                    (añadido a una lista)
Todos guardan también el nombre del juego, por si algún día lo borras del todo.
"""

from __future__ import annotations

import json
from datetime import date

from .basedatos import ahora, conexion


def registrar(conn, juego_id: int | None, tipo: str, nombre: str = "", **datos) -> None:
    """Apunta un evento. Recibe la conexión abierta para que vaya en la misma transacción que el cambio."""
    datos = {"nombre": nombre, **{k: v for k, v in datos.items() if v is not None}}
    conn.execute("INSERT INTO eventos (juego_id, tipo, datos, creado_en) VALUES (?, ?, ?, ?)",
                 (juego_id, tipo, json.dumps(datos, ensure_ascii=False), ahora()))


def _evento(fila) -> dict:
    evento = dict(fila)
    try:
        evento["datos"] = json.loads(evento.get("datos") or "{}")
    except json.JSONDecodeError:
        evento["datos"] = {}
    return evento


def listar(limite: int = 60, antes_de: int | None = None, juego_id: int | None = None) -> list[dict]:
    """Los eventos más recientes primero. "antes_de" (un id) sirve para ir cargando más al hacer scroll."""
    sql = "SELECT id, juego_id, tipo, datos, creado_en FROM eventos WHERE 1 = 1"
    parametros: list = []
    if antes_de:
        sql += " AND id < ?"
        parametros.append(antes_de)
    if juego_id:
        sql += " AND juego_id = ?"
        parametros.append(juego_id)
    sql += " ORDER BY id DESC LIMIT ?"
    parametros.append(max(1, min(limite, 500)))
    with conexion() as conn:
        return [_evento(f) for f in conn.execute(sql, parametros).fetchall()]


def resumen(meses: int = 12) -> dict:
    """Cifras por mes de los últimos meses: juegos completados, empezados y añadidos.

    Un juego que añades directamente como "Completado" no cuenta como completado ese mes
    (puede que lo terminaras hace años): solo cuentan los que pasan a completado estando en la app.
    """
    hoy = date.today()
    claves = []
    anio, mes = hoy.year, hoy.month
    for _ in range(meses):
        claves.append(f"{anio:04d}-{mes:02d}")
        mes -= 1
        if mes == 0:
            anio, mes = anio - 1, 12
    claves.reverse()
    por_mes = {c: {"mes": c, "completados": 0, "empezados": 0, "anadidos": 0} for c in claves}

    with conexion() as conn:
        filas = conn.execute(
            "SELECT juego_id, tipo, datos, creado_en FROM eventos WHERE creado_en >= ? ORDER BY id",
            (f"{claves[0]}-01",),
        ).fetchall()
        completados_anio = conn.execute(
            """SELECT COUNT(DISTINCT juego_id) FROM eventos
               WHERE tipo = 'estado' AND json_extract(datos, '$.a') = 'completado' AND creado_en >= ?""",
            (f"{hoy.year:04d}-01-01",),
        ).fetchone()[0]

    for fila in filas:
        clave = fila["creado_en"][:7]
        if clave not in por_mes:
            continue
        datos = _evento(fila)["datos"]
        if fila["tipo"] == "anadido":
            por_mes[clave]["anadidos"] += 1
        elif fila["tipo"] == "estado" and datos.get("a") == "completado":
            por_mes[clave]["completados"] += 1
        elif fila["tipo"] == "estado" and datos.get("a") == "jugando":
            por_mes[clave]["empezados"] += 1

    return {"meses": list(por_mes.values()), "completados_este_anio": completados_anio, "anio": hoy.year}


def completados_por_juego() -> dict[int, str]:
    """Fecha en que completaste cada juego por última vez: {juego_id: '2026-11-03 21:10:00'}."""
    with conexion() as conn:
        filas = conn.execute(
            """SELECT juego_id, MAX(creado_en) AS cuando FROM eventos
               WHERE tipo = 'estado' AND json_extract(datos, '$.a') = 'completado' AND juego_id IS NOT NULL
               GROUP BY juego_id"""
        ).fetchall()
    return {f["juego_id"]: f["cuando"] for f in filas}
