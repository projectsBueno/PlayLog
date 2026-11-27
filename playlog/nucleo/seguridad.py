"""Contraseña opcional para entrar en Playlog.

Si pones una contraseña en playlog.toml (o en la variable de entorno PLAYLOG_CONTRASENA), la app
la pedirá al entrar. Al acertarla, el servidor te da una "cookie de sesión": un texto firmado que
el navegador guarda y enseña en cada petición, para no tener que escribir la contraseña cada vez.

La firma se hace con HMAC: es como un sello que solo el servidor sabe poner (usa una clave secreta
guardada en datos/.secreto). Si alguien intentara fabricarse una cookie, el sello no coincidiría.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import time

from .. import config

NOMBRE_COOKIE = "playlog_sesion"
DURACION = 90 * 24 * 3600   # 90 días

_contrasena = ""


def configurar(contrasena: str) -> None:
    global _contrasena
    _contrasena = contrasena or ""


def activa() -> bool:
    return bool(_contrasena)


def _clave() -> bytes:
    archivo = config.CARPETA_DATOS / ".secreto"
    if not archivo.exists():
        config.CARPETA_DATOS.mkdir(parents=True, exist_ok=True)
        archivo.write_text(secrets.token_hex(32), encoding="utf-8")
    # La contraseña entra en la clave: si la cambias, las sesiones antiguas dejan de valer
    return hashlib.sha256((archivo.read_text(encoding="utf-8").strip() + _contrasena).encode()).digest()


def _firma(texto: str) -> str:
    return hmac.new(_clave(), texto.encode(), hashlib.sha256).hexdigest()


def comprobar_contrasena(intento: str) -> bool:
    # compare_digest tarda lo mismo acierte o falle: así no se puede adivinar letra a letra midiendo tiempos
    return activa() and hmac.compare_digest((intento or "").encode(), _contrasena.encode())


def crear_token() -> str:
    caduca = str(int(time.time()) + DURACION)
    return f"{caduca}.{_firma(caduca)}"


def token_valido(token: str | None) -> bool:
    if not activa():
        return True
    if not token or "." not in token:
        return False
    caduca, firma = token.split(".", 1)
    return caduca.isdigit() and int(caduca) > time.time() and hmac.compare_digest(firma, _firma(caduca))
