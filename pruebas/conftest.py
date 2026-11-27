"""Preparación común de las pruebas.

Cada prueba trabaja con una carpeta de datos temporal y vacía: así nunca se toca tu biblioteca
de verdad, y cada prueba empieza desde cero (no depende de lo que hiciera la anterior).
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from playlog import config  # noqa: E402
from playlog.nucleo import basedatos, imagenes  # noqa: E402


@pytest.fixture(autouse=True)
def datos_temporales(tmp_path, monkeypatch):
    """Redirige la carpeta de datos a una carpeta temporal durante la prueba."""
    monkeypatch.setattr(config, "CARPETA_DATOS", tmp_path)
    monkeypatch.setattr(config, "ARCHIVO_BD", tmp_path / "playlog.db")
    monkeypatch.setattr(config, "CARPETA_COPIAS", tmp_path / "copias")
    monkeypatch.setattr(config, "CARPETA_CACHE", tmp_path / "cache")
    monkeypatch.setattr(imagenes, "_colores", None)
    basedatos.inicializar()
    yield tmp_path


@pytest.fixture
def cliente():
    """Un "navegador de mentira" que habla con la API sin arrancar un servidor de verdad."""
    from fastapi.testclient import TestClient

    from playlog.servidor import crear_app

    with TestClient(crear_app(contrasena="")) as c:
        yield c
