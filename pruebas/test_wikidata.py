"""Pruebas de wikidata.py sin conectarse a internet.

En lugar de llamar a Wikidata, se sustituye la función que hace las peticiones (_pedir) por una
"falsa" que devuelve respuestas preparadas con la misma forma que las reales. A esto se le llama
usar un "doble" o "mock": así las pruebas son rápidas y no dependen de la conexión.
"""

import pytest

from playlog.nucleo import wikidata
from playlog.nucleo.texto import normalizar


def afirmacion(valor, rank="normal"):
    return {"mainsnak": {"snaktype": "value", "datavalue": {"value": valor}}, "rank": rank}


def elemento(qid):
    return afirmacion({"entity-type": "item", "id": qid})


def fecha(texto, precision=11):
    return afirmacion({"time": texto, "precision": precision})


HOLLOW_KNIGHT = {
    "labels": {"es": {"language": "es", "value": "Hollow Knight"}},
    "descriptions": {"es": {"language": "es", "value": "videojuego de 2017"}},
    "claims": {
        "P577": [fecha("+2018-06-12T00:00:00Z"), fecha("+2017-02-24T00:00:00Z"), fecha("+2010-01-01T00:00:00Z", 11)],
        "P178": [elemento("Q100")],
        "P123": [elemento("Q100")],
        "P136": [elemento("Q200"), elemento("Q201")],
        "P400": [elemento("Q300"), elemento("Q301"), elemento("Q302")],
        "P404": [elemento("Q400")],
    },
}
# La fecha de 2010 está marcada como obsoleta: no debe contar
HOLLOW_KNIGHT["claims"]["P577"][2]["rank"] = "deprecated"

ETIQUETAS = {
    "Q100": {"en": "Team Cherry"},
    "Q200": {"es": "metroidvania", "en": "Metroidvania"},
    "Q201": {"es": "videojuego de acción-aventura", "en": "action-adventure game"},
    "Q300": {"es": "Microsoft Windows", "en": "Microsoft Windows"},
    "Q301": {"es": "Nintendo Switch", "en": "Nintendo Switch"},
    "Q302": {"es": "PlayStation 4", "en": "PlayStation 4"},
    "Q400": {"es": "un jugador", "en": "single-player video game"},
}


def test_ficha_desde_entidad():
    ficha = wikidata.ficha_desde_entidad("Q123", HOLLOW_KNIGHT, ETIQUETAS)
    assert ficha["nombre"] == "Hollow Knight"
    assert ficha["anio"] == 2017 and ficha["fecha"] == "2017-02-24"   # la más antigua, ignorando la obsoleta
    assert ficha["compania"] == "Team Cherry"                          # sin etiqueta en español: usa la inglesa
    assert ficha["categorias"] == ["Acción", "Aventura", "Metroidvania"]
    assert ficha["plataformas"] == ["PC", "PlayStation 4", "Nintendo Switch"]   # en el orden de tu lista


def test_traducciones():
    assert wikidata.plataformas_de(["Nintendo Switch 2"]) == ["Nintendo Switch 2"]
    assert wikidata.plataformas_de(["Android", "iOS"]) == ["Móvil"]
    assert wikidata.categorias_de(["role-playing video game", "cooperative video game"]) == ["RPG", "Cooperativo"]
    assert wikidata.categorias_de(["survival horror"]) == ["Terror"]


def test_fecha_solo_con_anio():
    entidad = {"claims": {"P577": [fecha("+1985-00-00T00:00:00Z", 9)]}}
    assert wikidata._primera_fecha(entidad) == (1985, None)


def test_normalizar_y_coincidencia():
    assert normalizar("Pokémon: Edición Y") == "pokemon edicion y"
    fichas = [{"nombre": "Hollow Knight: Silksong"}, {"nombre": "Hollow Knight"}]
    assert wikidata.mejor_coincidencia("hollow knight", fichas)["nombre"] == "Hollow Knight"
    assert wikidata.mejor_coincidencia("Hollow", fichas) is None


def test_buscar_con_respuestas_simuladas(monkeypatch):
    """La búsqueda completa: 3 peticiones (buscar, fichas, etiquetas), simuladas."""
    peticiones = []

    def pedir_falso(parametros):
        peticiones.append(parametros)
        if parametros["action"] == "query":
            assert "haswbstatement:P31=Q7889" in parametros["srsearch"]
            return {"query": {"search": [{"title": "Q123"}, {"title": "Q999"}]}}
        if parametros["props"] == "labels":
            return {"entities": {q: {"labels": {k: {"value": v} for k, v in e.items()}} for q, e in ETIQUETAS.items()}}
        return {"entities": {"Q123": HOLLOW_KNIGHT, "Q999": {"labels": {"en": {"value": "Hollow Knight: Silksong"}}}}}

    monkeypatch.setattr(wikidata, "_pedir", pedir_falso)
    wikidata._cache.clear()   # vacía la caché de búsquedas entre pruebas
    fichas = wikidata.buscar("hollow knight")
    assert [f["nombre"] for f in fichas] == ["Hollow Knight", "Hollow Knight: Silksong"]
    assert fichas[0]["compania"] == "Team Cherry"
    assert len(peticiones) == 3


def test_sin_conexion(monkeypatch):
    def sin_red(*_):
        raise OSError("sin red")
    monkeypatch.setattr(wikidata.urllib.request, "urlopen", sin_red)
    wikidata._cache.clear()
    with pytest.raises(wikidata.ErrorWikidata):
        wikidata.buscar("zelda")
