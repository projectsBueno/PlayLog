"""Playlog: tu biblioteca personal de videojuegos.

Este paquete es el "backend" (la cocina de la aplicación): guarda los datos, los ordena,
los valida y se los sirve a la interfaz a través de una API web.

    playlog/
      config.py      ajustes generales: estados, categorías, plataformas, opciones...
      nucleo/        la lógica de verdad: base de datos, juegos, sagas, listas, copias...
      api/           las "ventanillas" por las que la interfaz pide y envía datos (FastAPI)
      servidor.py    junta todo en una aplicación web
      web/           la interfaz ya compilada (la genera la carpeta interfaz/ con Svelte)
"""

from .config import NOMBRE_APP, VERSION

__all__ = ["NOMBRE_APP", "VERSION"]
