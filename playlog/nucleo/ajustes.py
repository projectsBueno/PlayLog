"""Tus preferencias (estilo, tema, color, imagen de fondo, qué se ve en Inicio...).

Se guardan en la base de datos (tabla "ajustes", un valor JSON por clave), así son las mismas
en todos tus aparatos: si cambias el estilo en el ordenador, el móvil lo verá igual.
"""

from __future__ import annotations

import json

from .. import config
from .basedatos import conexion
from .juegos import ErrorDatos


def _opcion(opciones):
    def comprobar(valor):
        if valor not in opciones:
            raise ErrorDatos(f"Valor no válido: {valor}")
        return valor
    return comprobar


def _entero(minimo, maximo):
    def comprobar(valor):
        try:
            numero = int(valor)
        except (TypeError, ValueError) as error:
            raise ErrorDatos(f"Se esperaba un número: {valor}") from error
        return max(minimo, min(maximo, numero))
    return comprobar


def _booleano(valor):
    return bool(valor)


def _ruta_o_nada(valor):
    if valor in (None, ""):
        return None
    return str(valor)[:300]


# Cómo se comprueba cada ajuste antes de guardarlo (lo que no esté aquí no se acepta)
VALIDADORES = {
    "estilo": _opcion(config.ESTILOS),
    "tema": _opcion(config.TEMAS),
    "acento": _opcion(config.ACENTOS),
    "fondo_imagen": _ruta_o_nada,
    "fondo_oscurecer": _entero(0, 95),
    "fondo_desenfoque": _entero(0, 30),
    "inicio_marcador": _booleano,
    "inicio_cola": _booleano,
    "inicio_completados": _booleano,
    "inicio_actividad": _booleano,
    "tamano_portadas": _opcion(config.TAMANOS_PORTADA),
    "animaciones": _booleano,
    "pagina_inicial": _opcion(config.PAGINAS),
    "reto_anual": _entero(0, 999),
}


def obtener() -> dict:
    """Los ajustes guardados, con los valores por defecto en lo que no hayas cambiado nunca."""
    ajustes = dict(config.AJUSTES_POR_DEFECTO)
    with conexion() as conn:
        for fila in conn.execute("SELECT clave, valor FROM ajustes"):
            if fila["clave"] in VALIDADORES:
                try:
                    ajustes[fila["clave"]] = VALIDADORES[fila["clave"]](json.loads(fila["valor"]))
                except (ErrorDatos, json.JSONDecodeError):
                    pass   # un valor estropeado se ignora: queda el de por defecto
    return ajustes


def guardar(cambios: dict) -> dict:
    """Guarda uno o varios ajustes y devuelve todos los ajustes ya actualizados."""
    validos = {}
    for clave, valor in cambios.items():
        if clave not in VALIDADORES:
            raise ErrorDatos(f"Ajuste desconocido: {clave}")
        validos[clave] = VALIDADORES[clave](valor)
    with conexion() as conn:
        conn.executemany("INSERT OR REPLACE INTO ajustes (clave, valor) VALUES (?, ?)",
                         [(c, json.dumps(v, ensure_ascii=False)) for c, v in validos.items()])
    return obtener()


def restablecer() -> dict:
    with conexion() as conn:
        conn.execute("DELETE FROM ajustes")
    return obtener()
