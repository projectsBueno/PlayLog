"""Pequeñas utilidades para trabajar con textos."""

from __future__ import annotations

import re
import unicodedata


def normalizar(nombre: str | None) -> str:
    """'Pokémon: Edición Y' -> 'pokemon edicion y'.

    Sirve para comparar nombres sin fijarse en mayúsculas, tildes ni signos de puntuación
    (por ejemplo, para avisarte de que un juego ya está en tu biblioteca).
    """
    sin_tildes = unicodedata.normalize("NFKD", nombre or "").encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", sin_tildes.lower()).split())


def limpio(texto, largo: int | None = None) -> str | None:
    """Quita espacios sobrantes; un texto vacío se convierte en None (así se guarda en la base de datos)."""
    if texto is None:
        return None
    texto = str(texto).strip()
    if largo:
        texto = texto[:largo]
    return texto or None
