"""Conectar el móvil: averiguar la dirección del ordenador en tu red y dibujar un código QR.

Cuando arrancas Playlog en el ordenador, el móvil puede abrirlo si está conectado al mismo
wifi, entrando en http://<IP del ordenador>:8000. Esa IP suele ser algo como 192.168.1.35.
Escanear el QR con la cámara del móvil te ahorra escribirla.
"""

from __future__ import annotations

import socket

import segno


def direcciones_locales() -> list[str]:
    """Las direcciones IPv4 de este ordenador en la red local (sin 127.0.0.1)."""
    encontradas: list[str] = []
    # Truco: "conectar" un socket UDP hacia fuera no envía nada, pero dice qué IP usaría el ordenador
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            encontradas.append(s.getsockname()[0])
    except OSError:
        pass
    try:
        for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
            encontradas.append(ip)
    except OSError:
        pass
    unicas = [ip for ip in dict.fromkeys(encontradas) if not ip.startswith("127.")]
    # Primero las típicas de casa (192.168.x.x), luego el resto
    return sorted(unicas, key=lambda ip: (not ip.startswith("192.168."), not ip.startswith("10."), ip))


def qr_svg(texto: str) -> str:
    """Un código QR en formato SVG (dibujo vectorial), listo para meterlo en la página."""
    codigo = segno.make(texto, error="m")
    return codigo.svg_inline(scale=6, border=2, dark="#000000", light="#ffffff")
