"""Arranca Playlog:  python -m playlog

Opciones:
    --puerto 8080          usar otro puerto (por defecto 8000)
    --sin-navegador        no abrir el navegador al arrancar
    --solo-este-equipo     no dejar que entren otros aparatos de tu red (el móvil no podrá conectarse)
"""

from __future__ import annotations

import argparse
import os
import socket
import sys
import textwrap
import threading
import urllib.error
import urllib.request
import webbrowser

import uvicorn

from . import NOMBRE_APP, VERSION, config
from .nucleo import red


def puerto_libre(host: str, puerto: int) -> bool:
    """Intenta "reservar" el puerto un instante: si otro programa lo está usando, falla."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as prueba:
        if os.name != "nt":   # en Linux/Mac, un puerto recién liberado tarda en poder reutilizarse sin esto
            prueba.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            prueba.bind(("" if host == "0.0.0.0" else host, puerto))
            return True
        except OSError:
            return False


def es_playlog(puerto: int) -> bool:
    """¿Lo que escucha en ese puerto es otro Playlog? (responde a /api/version)"""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{puerto}/api/version", timeout=2) as respuesta:
            return "version" in respuesta.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:   # con contraseña responde 401, pero es Playlog igualmente
        return error.code == 401
    except OSError:
        return False


def main() -> None:
    # Si la consola no sabe escribir algún carácter (tildes, símbolos...), que lo sustituya en vez de fallar
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(prog="python -m playlog", description=f"{NOMBRE_APP}: tu biblioteca de videojuegos")
    parser.add_argument("--puerto", type=int, help="puerto del servidor (por defecto 8000)")
    parser.add_argument("--sin-navegador", action="store_true", help="no abrir el navegador al arrancar")
    parser.add_argument("--solo-este-equipo", action="store_true", help="no aceptar conexiones de otros aparatos")
    argumentos = parser.parse_args()

    ajustes = config.leer_config_servidor()
    puerto = argumentos.puerto or int(ajustes["puerto"])
    host = "127.0.0.1" if argumentos.solo_este_equipo else ajustes["host"]

    if not puerto_libre(host, puerto):
        if es_playlog(puerto):
            print(f"\n  {NOMBRE_APP} ya estaba en marcha (en otra ventana). Te abro el navegador.\n")
            if not argumentos.sin_navegador:
                webbrowser.open(f"http://localhost:{puerto}")
            return
        print(f"\n  El puerto {puerto} lo está usando otro programa.")
        print(f"  Arranca Playlog en otro, por ejemplo:  iniciar.bat --puerto {puerto + 80}\n")
        sys.exit(1)

    print()
    print(f"  {NOMBRE_APP} {VERSION}")
    print(f"  Tus datos se guardan en: {config.CARPETA_DATOS}")
    if config.AVISO_DATOS:
        print(textwrap.fill(config.AVISO_DATOS, width=78, initial_indent="  » ", subsequent_indent="    "))
    print()
    print(f"  En este ordenador:   http://localhost:{puerto}")
    if host != "127.0.0.1":
        for ip in red.direcciones_locales():
            print(f"  Desde el móvil:      http://{ip}:{puerto}   (conectado al mismo wifi)")
    if ajustes["contrasena"]:
        print("  Contraseña:          activada (playlog.toml)")
    print()
    print("  Para pararlo, cierra esta ventana o pulsa Ctrl+C.")
    print()

    if ajustes["abrir_navegador"] and not argumentos.sin_navegador:
        threading.Timer(1.2, webbrowser.open, args=(f"http://localhost:{puerto}",)).start()

    uvicorn.run("playlog.servidor:app", host=host, port=puerto, log_level="warning")


if __name__ == "__main__":
    main()
