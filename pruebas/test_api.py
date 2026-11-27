"""Pruebas de la API web: lo mismo que haría la interfaz, pero sin navegador."""

import io

from PIL import Image

from playlog.nucleo import seguridad


def png(color=(200, 60, 90), tamano=(300, 400)) -> bytes:
    salida = io.BytesIO()
    Image.new("RGB", tamano, color).save(salida, format="PNG")
    return salida.getvalue()


def test_arranque_vacio(cliente):
    datos = cliente.get("/api/arranque").json()
    assert datos["juegos"] == [] and datos["ajustes"]["estilo"] == "moderno"
    assert "jugando" in datos["catalogo"]["estados"] and "PC" in datos["catalogo"]["plataformas"]


def test_flujo_completo_de_un_juego(cliente):
    juego = cliente.post("/api/juegos", json={"nombre": "Hades", "estado": "pendiente", "plataforma": "PC"}).json()
    assert juego["orden"] == 1
    juego = cliente.post(f"/api/juegos/{juego['id']}/estado", json={"estado": "jugando"}).json()
    assert juego["estado"] == "jugando" and juego["orden"] is None
    juego = cliente.post(f"/api/juegos/{juego['id']}/completar", json={"valoracion": 9.5, "descripcion": "Top"}).json()
    assert juego["estado"] == "completado" and juego["valoracion"] == 9.5
    juego = cliente.patch(f"/api/juegos/{juego['id']}", json={"anio": 2020, "categorias": ["Roguelike"]}).json()
    assert juego["anio"] == 2020 and juego["descripcion"] == "Top"
    assert cliente.post(f"/api/juegos/{juego['id']}/favorito").json()["favorito"] is True
    assert cliente.delete(f"/api/juegos/{juego['id']}").json()["en_papelera"] is True
    assert cliente.get("/api/arranque").json()["papelera"] == 1
    assert cliente.delete("/api/papelera").json() == {"borrados": 1}
    eventos = cliente.get("/api/actividad").json()
    assert [e["tipo"] for e in eventos][:2] == ["papelera", "favorito"]


def test_errores_legibles(cliente):
    respuesta = cliente.post("/api/juegos", json={"nombre": "X", "estado": "inventado"})
    assert respuesta.status_code == 400 and "no existe" in respuesta.json()["detalle"]
    respuesta = cliente.post("/api/juegos", json={"nombre": ""})
    assert respuesta.status_code == 422 and "nombre" in respuesta.json()["detalle"]
    assert cliente.get("/api/juegos/999").status_code == 404


def test_listas_y_sagas_por_la_api(cliente):
    ids = [cliente.post("/api/juegos", json={"nombre": n}).json()["id"] for n in ("A", "B", "C")]
    lista = cliente.post("/api/listas", json={"nombre": "Top", "juegos_ids": ids[:2]}).json()
    lista = cliente.put(f"/api/listas/{lista['id']}/orden", json={"ids": [ids[1], ids[0]]}).json()
    assert lista["juegos_ids"] == [ids[1], ids[0]]
    assert cliente.post("/api/listas", json={"nombre": "top"}).status_code == 400
    saga = cliente.post("/api/sagas", json={"nombre": "Saga", "juegos_ids": ids}).json()
    assert cliente.put(f"/api/sagas/{saga['id']}", json={"nombre": "Saga 2", "juegos_ids": ids[:1]}).json()["juegos_ids"] == ids[:1]
    assert cliente.delete(f"/api/sagas/{saga['id']}").status_code == 204
    cola = cliente.put("/api/cola", json={"ids": [ids[2], ids[0], ids[1]]}).json()
    assert [j["id"] for j in cola] == [ids[2], ids[0], ids[1]]


def test_imagenes_y_miniaturas(cliente):
    respuesta = cliente.post("/api/imagenes", files={"archivo": ("portada.png", png(), "image/png")}, data={"tipo": "portadas"})
    datos = respuesta.json()
    assert datos["ruta"].startswith("portadas/") and datos["ruta"].endswith(".webp")
    assert datos["color"] is not None
    assert cliente.get(f"/media/{datos['ruta']}").status_code == 200
    miniatura = cliente.get(f"/media/m/160/{datos['ruta']}")
    assert miniatura.status_code == 200
    assert Image.open(io.BytesIO(miniatura.content)).width == 160
    # No se puede salir de la carpeta de datos con "../" (ni siquiera escrito de forma camuflada)
    assert cliente.get("/media/..%2Fplaylog.db").status_code == 404
    assert cliente.get("/media/portadas%2F..%2F..%2Fplaylog.db").status_code == 404
    assert b"SQLite" not in cliente.get("/..%2Fdatos%2Fplaylog.db").content
    assert cliente.post("/api/imagenes", files={"archivo": ("x.png", b"no soy una imagen", "image/png")}).status_code == 400
    # La imagen sin usar aparece en mantenimiento y se puede borrar
    assert cliente.get("/api/mantenimiento").json()["sobrantes"] == 1
    assert cliente.post("/api/mantenimiento/limpiar").json()["borradas"] == 1


def test_exportar_importar(cliente):
    cliente.post("/api/juegos", json={"nombre": "Celeste", "estado": "completado"})
    csv = cliente.get("/api/exportar/csv")
    assert csv.status_code == 200 and "Celeste" in csv.content.decode("utf-8-sig")
    analisis = cliente.post("/api/importar/analizar", files={"archivo": ("b.csv", csv.content, "text/csv")}).json()
    assert analisis["total"] == 1 and analisis["repetidos"] == 1
    resultado = cliente.post("/api/importar", files={"archivo": ("b.csv", csv.content, "text/csv")},
                             data={"saltar_repetidos": "false"}).json()
    assert resultado["anadidos"] == 1


def test_copias_por_la_api(cliente):
    cliente.post("/api/juegos", json={"nombre": "Uno"})
    copia = cliente.post("/api/copias", json={"etiqueta": "mi copia"}).json()
    assert copia["etiqueta"] == "mi copia"
    cliente.post("/api/juegos", json={"nombre": "Dos"})
    assert cliente.post(f"/api/copias/{copia['nombre']}/restaurar").json() == {"ok": True}
    assert len(cliente.get("/api/arranque").json()["juegos"]) == 1
    completa = cliente.get("/api/copias/completa")
    assert completa.status_code == 200 and completa.content[:2] == b"PK"
    assert cliente.post("/api/copias/restaurar", files={"archivo": ("c.zip", completa.content, "application/zip")}).status_code == 200


def test_contrasena():
    from fastapi.testclient import TestClient

    from playlog.servidor import crear_app

    with TestClient(crear_app(contrasena="secreta")) as c:
        assert c.get("/api/arranque").status_code == 401
        assert c.get("/api/sesion").json() == {"activa": True, "autenticado": False, "app": "Playlog"}
        assert c.post("/api/sesion", json={"contrasena": "mal"}).status_code == 401
        assert c.post("/api/sesion", json={"contrasena": "secreta"}).status_code == 200
        assert c.get("/api/arranque").status_code == 200
    seguridad.configurar("")


def test_conexion_y_qr(cliente):
    datos = cliente.get("/api/conexion").json()
    assert datos["qr"].startswith("<svg") and datos["principal"].startswith("http")
