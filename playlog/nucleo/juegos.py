"""Juegos: añadir, leer, cambiar, ordenar la cola y mandar a la papelera.

Un juego es un diccionario con estas claves (las mismas que en Playlog 3):
    id, nombre, compania, anio, valoracion (0-10), categorias (lista), foto, descripcion (tus notas),
    plataforma, estado, favorito, creado_en, actualizado_en, orden (puesto en la cola), eliminado_en

Reglas que se cumplen siempre (aunque el cambio venga del móvil, de la tabla o de una importación):
    - Un juego que pasa a "pendiente" se pone al final de tu cola.
    - Un juego que deja de estar pendiente sale de la cola y el resto se renumera (1, 2, 3...).
    - Borrar un juego lo manda a la papelera; de ahí se puede recuperar o borrar del todo.
    - Cada cambio importante queda apuntado en tu actividad (ver actividad.py).
"""

from __future__ import annotations

from .. import config
from . import actividad
from .basedatos import ahora, conexion
from .texto import limpio, normalizar

COLUMNAS = ("id, nombre, compania, anio, valoracion, categoria, foto, descripcion, plataforma, estado, "
            "favorito, creado_en, actualizado_en, orden, eliminado_en")


class ErrorDatos(ValueError):
    """Un error con un mensaje pensado para enseñárselo al usuario tal cual."""


class NoEncontrado(LookupError):
    """El juego (o la saga, o la lista) que se pide no existe."""


# ---------------------------------------------------------------------
# Conversión fila <-> diccionario
# ---------------------------------------------------------------------
def _juego(fila) -> dict | None:
    if fila is None:
        return None
    juego = dict(fila)
    juego["categorias"] = [c.strip() for c in (juego.pop("categoria", None) or "").split(",") if c.strip()]
    juego["favorito"] = bool(juego["favorito"])
    juego["en_papelera"] = bool(juego.get("eliminado_en"))
    return juego


def _numero(valor, tipo=float):
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        return None
    try:
        return tipo(str(valor).replace(",", "."))
    except ValueError as error:
        raise ErrorDatos(f"«{valor}» no es un número válido.") from error


def _valores(datos: dict, parcial: bool = False) -> dict:
    """Convierte lo que llega de la interfaz en columnas de la tabla, comprobando cada dato.

    parcial=True: solo se tocan los campos que vienen (para cambios sueltos, como la edición en la tabla).
    """
    valores: dict = {}

    def viene(campo):
        return campo in datos or not parcial

    if viene("nombre"):
        nombre = limpio(datos.get("nombre"), config.LARGO_NOMBRE)
        if not nombre:
            raise ErrorDatos("El juego necesita un nombre.")
        valores["nombre"] = nombre
    if viene("compania"):
        valores["compania"] = limpio(datos.get("compania"), 120)
    if viene("anio"):
        anio = _numero(datos.get("anio"), int)
        if anio is not None and not config.ANIO_MINIMO <= anio <= config.ANIO_MAXIMO:
            raise ErrorDatos(f"El año tiene que estar entre {config.ANIO_MINIMO} y {config.ANIO_MAXIMO}.")
        valores["anio"] = anio
    if viene("valoracion"):
        nota = _numero(datos.get("valoracion"))
        if nota is not None:
            if not 0 <= nota <= 10:
                raise ErrorDatos("La valoración va de 0 a 10.")
            nota = round(nota, 1)
        valores["valoracion"] = nota
    if viene("categorias"):
        categorias = datos.get("categorias") or []
        if isinstance(categorias, str):
            categorias = categorias.split(",")
        unicas = list(dict.fromkeys(c.strip()[:40] for c in categorias if c and c.strip()))
        valores["categoria"] = ", ".join(unicas) or None
    if viene("foto"):
        valores["foto"] = limpio(datos.get("foto"), 300)
    if viene("descripcion"):
        valores["descripcion"] = limpio(datos.get("descripcion"), config.LARGO_NOTAS)
    if viene("plataforma"):
        valores["plataforma"] = limpio(datos.get("plataforma"), 60)
    if viene("favorito"):
        valores["favorito"] = 1 if datos.get("favorito") else 0
    return valores


def _estado_valido(estado) -> str:
    if estado not in config.ESTADOS:
        raise ErrorDatos(f"El estado «{estado}» no existe.")
    return estado


# ---------------------------------------------------------------------
# Lectura
# ---------------------------------------------------------------------
def listar(incluir_papelera: bool = False) -> list[dict]:
    """Todos los juegos (por defecto, sin los de la papelera)."""
    condicion = "" if incluir_papelera else "WHERE eliminado_en IS NULL"
    with conexion() as conn:
        filas = conn.execute(f"SELECT {COLUMNAS} FROM juegos {condicion} ORDER BY id").fetchall()
    return [_juego(f) for f in filas]


def papelera() -> list[dict]:
    with conexion() as conn:
        filas = conn.execute(
            f"SELECT {COLUMNAS} FROM juegos WHERE eliminado_en IS NOT NULL ORDER BY eliminado_en DESC"
        ).fetchall()
    return [_juego(f) for f in filas]


def obtener(id_juego: int) -> dict:
    with conexion() as conn:
        juego = _juego(conn.execute(f"SELECT {COLUMNAS} FROM juegos WHERE id = ?", (id_juego,)).fetchone())
    if juego is None:
        raise NoEncontrado("Ese juego ya no está en tu biblioteca.")
    return juego


def _fila(conn, id_juego: int):
    fila = conn.execute(f"SELECT {COLUMNAS} FROM juegos WHERE id = ?", (id_juego,)).fetchone()
    if fila is None:
        raise NoEncontrado("Ese juego ya no está en tu biblioteca.")
    return fila


def duplicados(nombre: str, plataforma: str | None = None, excluir: int | None = None) -> list[dict]:
    """Juegos de tu biblioteca con el mismo nombre (sin fijarse en mayúsculas, tildes ni signos)."""
    objetivo = normalizar(nombre)
    if not objetivo:
        return []
    encontrados = [j for j in listar() if normalizar(j["nombre"]) == objetivo and j["id"] != excluir]
    if plataforma:
        encontrados = [j for j in encontrados if j.get("plataforma") == plataforma]
    return encontrados


# ---------------------------------------------------------------------
# La cola de pendientes
# ---------------------------------------------------------------------
def _poner_al_final(conn, id_juego: int) -> None:
    ultimo = conn.execute(
        "SELECT COALESCE(MAX(orden), 0) FROM juegos WHERE estado = 'pendiente' AND eliminado_en IS NULL AND id != ?",
        (id_juego,),
    ).fetchone()[0]
    conn.execute("UPDATE juegos SET orden = ? WHERE id = ?", (ultimo + 1, id_juego))


def _renumerar_cola(conn) -> None:
    """Deja la cola numerada 1, 2, 3... sin huecos (y saca de ella lo que ya no es pendiente)."""
    conn.execute("UPDATE juegos SET orden = NULL WHERE estado != 'pendiente' OR eliminado_en IS NOT NULL")
    ids = [f["id"] for f in conn.execute(
        """SELECT id FROM juegos WHERE estado = 'pendiente' AND eliminado_en IS NULL
           ORDER BY orden IS NULL, orden, creado_en, id"""
    )]
    conn.executemany("UPDATE juegos SET orden = ? WHERE id = ?", [(n, i) for n, i in enumerate(ids, start=1)])


def cola() -> list[dict]:
    """Tus pendientes en orden: el primero es el siguiente que vas a jugar."""
    with conexion() as conn:
        filas = conn.execute(
            f"""SELECT {COLUMNAS} FROM juegos WHERE estado = 'pendiente' AND eliminado_en IS NULL
                ORDER BY orden IS NULL, orden, creado_en"""
        ).fetchall()
    return [_juego(f) for f in filas]


def ordenar_cola(ids: list[int]) -> list[dict]:
    """Reordena la cola con el orden de "ids" (los pendientes que no estén en la lista van detrás)."""
    with conexion() as conn:
        pendientes = [f["id"] for f in conn.execute(
            "SELECT id FROM juegos WHERE estado = 'pendiente' AND eliminado_en IS NULL ORDER BY orden IS NULL, orden, creado_en"
        )]
        validos = set(pendientes)
        nuevos = [i for i in dict.fromkeys(ids) if i in validos]
        nuevos += [i for i in pendientes if i not in set(nuevos)]
        conn.executemany("UPDATE juegos SET orden = ? WHERE id = ?", [(n, i) for n, i in enumerate(nuevos, start=1)])
    return cola()


# ---------------------------------------------------------------------
# Escritura
# ---------------------------------------------------------------------
def crear(datos: dict) -> dict:
    """Añade un juego nuevo y devuelve el juego guardado (con su id)."""
    valores = _valores(datos)
    estado = _estado_valido(datos.get("estado") or "pendiente")
    marca = ahora()
    valores.update(estado=estado, creado_en=marca, actualizado_en=marca)
    with conexion() as conn:
        columnas = ", ".join(valores)
        huecos = ", ".join("?" for _ in valores)
        id_juego = conn.execute(f"INSERT INTO juegos ({columnas}) VALUES ({huecos})", tuple(valores.values())).lastrowid
        if estado == "pendiente":
            _poner_al_final(conn, id_juego)
        actividad.registrar(conn, id_juego, "anadido", valores["nombre"], estado=estado)
    return obtener(id_juego)


def _cambiar_estado(conn, fila, nuevo: str, valoracion=None) -> None:
    """Cambia el estado dentro de una transacción abierta, mantiene la cola y apunta la actividad."""
    anterior = fila["estado"]
    if anterior == nuevo:
        return
    conn.execute("UPDATE juegos SET estado = ?, actualizado_en = ? WHERE id = ?", (nuevo, ahora(), fila["id"]))
    if nuevo == "pendiente":
        _poner_al_final(conn, fila["id"])
    elif anterior == "pendiente":
        _renumerar_cola(conn)
    actividad.registrar(conn, fila["id"], "estado", fila["nombre"], de=anterior, a=nuevo,
                        valoracion=valoracion if nuevo == "completado" else None)


def actualizar(id_juego: int, cambios: dict) -> dict:
    """Cambia uno o varios campos de un juego (solo los que vengan en "cambios")."""
    cambios = dict(cambios)
    nuevo_estado = cambios.pop("estado", None)
    with conexion() as conn:
        fila = _fila(conn, id_juego)
        valores = _valores(cambios, parcial=True)
        if "favorito" in valores and bool(valores["favorito"]) != bool(fila["favorito"]):
            actividad.registrar(conn, id_juego, "favorito", valores.get("nombre", fila["nombre"]),
                                valor=bool(valores["favorito"]))
        if valores:
            valores["actualizado_en"] = ahora()
            asignaciones = ", ".join(f"{columna} = ?" for columna in valores)
            conn.execute(f"UPDATE juegos SET {asignaciones} WHERE id = ?", (*valores.values(), id_juego))
        if nuevo_estado is not None:
            fila = _fila(conn, id_juego)
            _cambiar_estado(conn, fila, _estado_valido(nuevo_estado),
                            valoracion=valores.get("valoracion", fila["valoracion"]))
    return obtener(id_juego)


def cambiar_estado(id_juego: int, estado: str) -> dict:
    return actualizar(id_juego, {"estado": estado})


def completar(id_juego: int, valoracion: float | None, descripcion: str | None) -> dict:
    """"¡Terminado!": pasa a completado con tu nota y tu opinión."""
    return actualizar(id_juego, {"estado": "completado", "valoracion": valoracion, "descripcion": descripcion})


def alternar_favorito(id_juego: int) -> dict:
    return actualizar(id_juego, {"favorito": not obtener(id_juego)["favorito"]})


def a_papelera(id_juego: int) -> dict:
    with conexion() as conn:
        fila = _fila(conn, id_juego)
        conn.execute("UPDATE juegos SET eliminado_en = ?, orden = NULL WHERE id = ?", (ahora(), id_juego))
        _renumerar_cola(conn)
        actividad.registrar(conn, id_juego, "papelera", fila["nombre"])
    return obtener(id_juego)


def restaurar(id_juego: int) -> dict:
    with conexion() as conn:
        fila = _fila(conn, id_juego)
        conn.execute("UPDATE juegos SET eliminado_en = NULL WHERE id = ?", (id_juego,))
        if fila["estado"] == "pendiente":
            _poner_al_final(conn, id_juego)
        actividad.registrar(conn, id_juego, "restaurado", fila["nombre"])
    return obtener(id_juego)


def borrar_definitivamente(ids: list[int] | None = None) -> int:
    """Borra del todo juegos de la papelera (todos si ids es None). Devuelve cuántos se han borrado."""
    with conexion() as conn:
        if ids is None:
            ids = [f["id"] for f in conn.execute("SELECT id FROM juegos WHERE eliminado_en IS NOT NULL")]
        else:
            marcadores = ",".join("?" for _ in ids) or "NULL"
            ids = [f["id"] for f in conn.execute(
                f"SELECT id FROM juegos WHERE eliminado_en IS NOT NULL AND id IN ({marcadores})", ids)]
        for id_juego in ids:
            conn.execute("DELETE FROM lista_juegos WHERE juego_id = ?", (id_juego,))
            conn.execute("DELETE FROM saga_juegos WHERE juego_id = ?", (id_juego,))
            conn.execute("DELETE FROM juegos WHERE id = ?", (id_juego,))
    return len(ids)


def anadir_en_bloque(nombres: list[str], estado: str = "pendiente", plataforma: str | None = None) -> dict:
    """Añade varios juegos solo con el nombre. Se salta los que ya tengas en esa plataforma."""
    _estado_valido(estado)
    anadidos, repetidos = [], []
    vistos = set()
    for nombre in nombres:
        nombre = limpio(nombre, config.LARGO_NOMBRE)
        if not nombre or normalizar(nombre) in vistos:
            continue
        vistos.add(normalizar(nombre))
        if duplicados(nombre, plataforma):
            repetidos.append(nombre)
        else:
            anadidos.append(crear({"nombre": nombre, "estado": estado, "plataforma": plataforma}))
    return {"anadidos": anadidos, "repetidos": repetidos}


ACCIONES_LOTE = {"estado", "favorito", "papelera", "plataforma", "categoria"}


def lote(ids: list[int], accion: str, valor=None) -> list[dict]:
    """Aplica la misma acción a varios juegos a la vez (selección múltiple en Biblioteca)."""
    if accion not in ACCIONES_LOTE:
        raise ErrorDatos(f"Acción desconocida: {accion}")
    resultado = []
    for id_juego in dict.fromkeys(ids):
        try:
            if accion == "estado":
                resultado.append(cambiar_estado(id_juego, valor))
            elif accion == "favorito":
                resultado.append(actualizar(id_juego, {"favorito": bool(valor)}))
            elif accion == "papelera":
                resultado.append(a_papelera(id_juego))
            elif accion == "plataforma":
                resultado.append(actualizar(id_juego, {"plataforma": valor}))
            elif accion == "categoria":
                juego = obtener(id_juego)
                if valor and valor not in juego["categorias"]:
                    resultado.append(actualizar(id_juego, {"categorias": [*juego["categorias"], valor]}))
        except NoEncontrado:
            continue
    return resultado


def fotos_en_uso() -> set[str]:
    """Rutas de todas las imágenes que usa algún juego (también en la papelera) o saga, o el fondo."""
    with conexion() as conn:
        rutas = {f[0] for f in conn.execute("SELECT foto FROM juegos WHERE foto IS NOT NULL")}
        rutas |= {f[0] for f in conn.execute("SELECT foto FROM sagas WHERE foto IS NOT NULL")}
        fondo = conn.execute("SELECT valor FROM ajustes WHERE clave = 'fondo_imagen'").fetchone()
    if fondo and fondo[0] and fondo[0] != "null":
        rutas.add(fondo[0].strip('"'))
    return {r.replace("\\", "/") for r in rutas if r}
