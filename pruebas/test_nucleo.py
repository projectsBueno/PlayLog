"""Pruebas del núcleo: las reglas de los juegos, la cola, las listas, las sagas y los ajustes.

Se ejecutan con:  python -m pytest
"""

import sqlite3

import pytest

from playlog import config
from playlog.nucleo import actividad, ajustes, basedatos, copias, intercambio, juegos, listas, sagas
from playlog.nucleo.juegos import ErrorDatos, NoEncontrado


def nuevo(nombre="Hades", **extra):
    return juegos.crear({"nombre": nombre, **extra})


# ---------------------------------------------------------------------
# Juegos
# ---------------------------------------------------------------------
def test_crear_y_leer_un_juego():
    juego = nuevo("Hollow Knight", plataforma="PC", anio=2017, categorias=["Metroidvania", "Indie", "Indie"],
                  valoracion=9.5, favorito=True, estado="completado")
    assert juego["id"] > 0
    assert juego["categorias"] == ["Metroidvania", "Indie"]          # sin repetidos
    assert juego["favorito"] is True and juego["en_papelera"] is False
    assert juegos.obtener(juego["id"])["nombre"] == "Hollow Knight"


def test_validaciones():
    with pytest.raises(ErrorDatos):
        nuevo("   ")
    with pytest.raises(ErrorDatos):
        nuevo("X", anio=1800)
    with pytest.raises(ErrorDatos):
        nuevo("X", valoracion=11)
    with pytest.raises(ErrorDatos):
        nuevo("X", estado="inventado")
    with pytest.raises(NoEncontrado):
        juegos.obtener(999)


def test_la_cola_se_mantiene_ordenada():
    a, b, c = nuevo("A"), nuevo("B"), nuevo("C")
    assert [j["nombre"] for j in juegos.cola()] == ["A", "B", "C"]
    juegos.ordenar_cola([c["id"], a["id"]])
    assert [j["nombre"] for j in juegos.cola()] == ["C", "A", "B"]
    juegos.cambiar_estado(a["id"], "jugando")                         # sale de la cola
    assert [(j["nombre"], j["orden"]) for j in juegos.cola()] == [("C", 1), ("B", 2)]
    juegos.cambiar_estado(a["id"], "pendiente")                       # vuelve al final
    assert [j["nombre"] for j in juegos.cola()] == ["C", "B", "A"]


def test_papelera_restaurar_y_borrar():
    juego = nuevo("Celeste")
    juegos.a_papelera(juego["id"])
    assert juegos.listar() == [] and len(juegos.papelera()) == 1
    assert juegos.cola() == []
    juegos.restaurar(juego["id"])
    assert juegos.cola()[0]["id"] == juego["id"]
    lista = listas.crear("Indies", juegos_ids=[juego["id"]])
    juegos.a_papelera(juego["id"])
    assert juegos.borrar_definitivamente(None) == 1
    assert listas.obtener(lista["id"])["juegos_ids"] == []


def test_actualizar_parcial_y_completar():
    juego = nuevo("Outer Wilds", plataforma="PC", valoracion=8)
    cambiado = juegos.actualizar(juego["id"], {"valoracion": None})
    assert cambiado["valoracion"] is None and cambiado["plataforma"] == "PC"
    hecho = juegos.completar(juego["id"], 10, "Increíble")
    assert hecho["estado"] == "completado" and hecho["valoracion"] == 10 and hecho["descripcion"] == "Increíble"


def test_duplicados_sin_fijarse_en_tildes():
    nuevo("Pokémon: Edición Y", plataforma="Nintendo Switch")
    assert len(juegos.duplicados("pokemon edicion y")) == 1
    assert juegos.duplicados("pokemon edicion y", plataforma="PC") == []


def test_anadir_en_bloque_y_lote():
    resultado = juegos.anadir_en_bloque(["Balatro", "Hades II", "balatro", ""], "pendiente", "PC")
    assert len(resultado["anadidos"]) == 2
    otra = juegos.anadir_en_bloque(["Balatro"], "pendiente", "PC")
    assert otra["repetidos"] == ["Balatro"]
    ids = [j["id"] for j in resultado["anadidos"]]
    cambiados = juegos.lote(ids, "estado", "completado")
    assert {j["estado"] for j in cambiados} == {"completado"}
    juegos.lote(ids, "categoria", "Roguelike")
    assert all("Roguelike" in j["categorias"] for j in juegos.listar())


# ---------------------------------------------------------------------
# Actividad
# ---------------------------------------------------------------------
def test_la_actividad_se_apunta_sola():
    juego = nuevo("Tunic")
    juegos.cambiar_estado(juego["id"], "jugando")
    juegos.completar(juego["id"], 8.5, None)
    juegos.alternar_favorito(juego["id"])
    tipos = [e["tipo"] for e in actividad.listar()]
    assert tipos == ["favorito", "estado", "estado", "anadido"]
    resumen = actividad.resumen()
    assert resumen["completados_este_anio"] == 1
    assert resumen["meses"][-1]["completados"] == 1 and resumen["meses"][-1]["empezados"] == 1
    assert juego["id"] in actividad.completados_por_juego()


# ---------------------------------------------------------------------
# Sagas y listas
# ---------------------------------------------------------------------
def test_sagas():
    a, b = nuevo("Dark Souls"), nuevo("Dark Souls III")
    saga = sagas.crear("Souls", None, [b["id"], a["id"], 999])
    assert saga["juegos_ids"] == [b["id"], a["id"]]                    # el 999 no existe
    saga = sagas.actualizar(saga["id"], "Dark Souls", None, [a["id"]])
    assert saga["nombre"] == "Dark Souls" and saga["juegos_ids"] == [a["id"]]
    sagas.eliminar(saga["id"])
    assert sagas.listar() == [] and len(juegos.listar()) == 2


def test_listas():
    a, b, c = nuevo("A"), nuevo("B"), nuevo("C")
    lista = listas.crear("Platinos", "Los que he platinado", [a["id"], b["id"]])
    with pytest.raises(ErrorDatos):
        listas.crear("platinos")                                        # nombre repetido
    lista = listas.anadir_juegos(lista["id"], [b["id"], c["id"]])
    assert lista["juegos_ids"] == [a["id"], b["id"], c["id"]]
    lista = listas.ordenar(lista["id"], [c["id"], a["id"]])
    assert lista["juegos_ids"] == [c["id"], a["id"], b["id"]]
    lista = listas.quitar_juego(lista["id"], a["id"])
    assert lista["juegos_ids"] == [c["id"], b["id"]]
    assert listas.actualizar(lista["id"], "Trofeos", None)["nombre"] == "Trofeos"


# ---------------------------------------------------------------------
# Ajustes
# ---------------------------------------------------------------------
def test_ajustes():
    assert ajustes.obtener()["estilo"] == "moderno"
    guardados = ajustes.guardar({"estilo": "synthwave", "tema": "claro", "fondo_oscurecer": 500})
    assert guardados["estilo"] == "synthwave" and guardados["fondo_oscurecer"] == 95
    with pytest.raises(ErrorDatos):
        ajustes.guardar({"estilo": "barroco"})
    with pytest.raises(ErrorDatos):
        ajustes.guardar({"clave_inventada": 1})
    assert ajustes.restablecer()["estilo"] == "moderno"


# ---------------------------------------------------------------------
# Importar / exportar y copias
# ---------------------------------------------------------------------
def test_csv_ida_y_vuelta():
    nuevo("Ori", plataforma="PC", categorias=["Plataformas"], valoracion=9, estado="completado", favorito=True)
    contenido = intercambio.exportar_csv(juegos.listar())
    leidos = intercambio.leer_csv(contenido)
    assert leidos[0]["nombre"] == "Ori" and leidos[0]["estado"] == "completado" and leidos[0]["favorito"] is True
    assert intercambio.importar({"juegos": leidos, "sagas": [], "listas": []})["saltados"] == 1


def test_csv_de_excel_con_punto_y_coma():
    texto = "Nombre;Estado;Nota;Año\nCeleste;Completados;9,5;2018\nRaro;??;abc;nunca\n".encode("latin-1")
    leidos = intercambio.leer_csv(texto)
    assert leidos[0] == {**leidos[0], "nombre": "Celeste", "estado": "completado", "valoracion": "9,5"}
    assert leidos[1]["estado"] == "pendiente" and leidos[1]["valoracion"] is None and leidos[1]["anio"] is None
    resultado = intercambio.importar({"juegos": leidos, "sagas": [], "listas": []})
    assert resultado["anadidos"] == 2
    assert juegos.duplicados("Celeste")[0]["valoracion"] == 9.5


def test_json_con_sagas_y_listas():
    a, b = nuevo("Zelda 1"), nuevo("Zelda 2")
    sagas.crear("Zelda", None, [a["id"], b["id"]])
    listas.crear("Clásicos", None, [a["id"]])
    contenido = intercambio.exportar_json(juegos.listar(), sagas.listar(), listas.listar())
    datos = intercambio.leer_json(contenido)
    assert intercambio.analizar(datos)["repetidos"] == 2


def test_copias_y_restaurar(datos_temporales):
    nuevo("Antes")
    copia = copias.crear_copia("prueba")
    nuevo("Después")
    copias.restaurar(copia)
    assert [j["nombre"] for j in juegos.listar()] == ["Antes"]
    assert any(c["etiqueta"] == "antes de restaurar" for c in copias.listar_copias())
    assert copias.copia_automatica() is not None and copias.copia_automatica() is None   # una al día


def test_migra_una_base_de_datos_de_playlog_3(datos_temporales):
    """Una juegos.db de la versión 3.8 (esquema v5) se convierte sola al formato nuevo."""
    antigua = datos_temporales / "antigua.db"
    conn = sqlite3.connect(antigua)
    conn.executescript("""
        CREATE TABLE juegos (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL DEFAULT '', compania TEXT,
            anio INTEGER, valoracion REAL, categoria TEXT, foto TEXT, descripcion TEXT, plataforma TEXT,
            estado TEXT NOT NULL DEFAULT 'completado', horas REAL, fecha_inicio TEXT, fecha_fin TEXT,
            favorito INTEGER NOT NULL DEFAULT 0, creado_en TEXT, actualizado_en TEXT, orden INTEGER, eliminado_en TEXT);
        CREATE TABLE sagas (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, foto TEXT, juegos_ids TEXT);
        CREATE TABLE ajustes (clave TEXT PRIMARY KEY, valor TEXT);
        CREATE TABLE listas (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL, descripcion TEXT,
            creado_en TEXT, actualizado_en TEXT);
        CREATE TABLE lista_juegos (lista_id INTEGER NOT NULL, juego_id INTEGER NOT NULL, anadido_en TEXT,
            PRIMARY KEY (lista_id, juego_id));
        INSERT INTO juegos (nombre, estado, categoria, creado_en) VALUES ('Batman', 'completado', 'Acción, Aventura', '2025-01-01 10:00:00');
        INSERT INTO juegos (nombre, estado, creado_en) VALUES ('Batman 2', 'pendiente', '2025-01-02 10:00:00');
        INSERT INTO sagas (nombre, juegos_ids) VALUES ('Arkham', '1,2');
        INSERT INTO listas (nombre, creado_en) VALUES ('Platinos', '2025-01-03 10:00:00');
        INSERT INTO lista_juegos VALUES (1, 2, '2025-01-03 10:00:00'), (1, 1, '2025-01-04 10:00:00');
        PRAGMA user_version = 5;
    """)
    conn.commit()
    conn.close()
    copias.restaurar(antigua)
    assert [j["nombre"] for j in juegos.listar()] == ["Batman", "Batman 2"]
    assert juegos.listar()[0]["categorias"] == ["Acción", "Aventura"]
    assert sagas.listar()[0]["juegos_ids"] == [1, 2]
    assert listas.listar()[0]["juegos_ids"] == [2, 1]
    with basedatos.conexion() as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == basedatos.VERSION_ESQUEMA
    assert config.ARCHIVO_BD.exists()


def test_carpeta_de_datos_fuera_de_la_nube(monkeypatch, tmp_path):
    """Si el proyecto está en Google Drive (u otra nube), la base de datos se guarda en una carpeta local."""
    from pathlib import Path

    from playlog import config

    assert config.en_la_nube(Path("I:/Mi unidad/Proyectos/GamingTracker"))
    assert config.en_la_nube(Path("C:/Users/ana/OneDrive - Empresa/juegos"))
    assert not config.en_la_nube(Path("C:/Users/ana/Documentos/playlog"))

    monkeypatch.delenv("PLAYLOG_DATOS", raising=False)
    monkeypatch.setattr(config, "leer_toml", lambda: {})
    monkeypatch.setattr(config, "carpeta_local", lambda: tmp_path / "local")
    monkeypatch.setattr(config, "RAIZ", tmp_path / "Mi unidad" / "playlog")
    carpeta, aviso = config.elegir_carpeta_datos()
    assert carpeta == tmp_path / "local" and aviso

    monkeypatch.setattr(config, "RAIZ", tmp_path / "Documentos" / "playlog")
    carpeta, aviso = config.elegir_carpeta_datos()
    assert carpeta == tmp_path / "Documentos" / "playlog" / "datos" and aviso is None

    monkeypatch.setenv("PLAYLOG_DATOS", str(tmp_path / "elegida"))
    assert config.elegir_carpeta_datos()[0] == (tmp_path / "elegida").resolve()
