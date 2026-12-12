import pytest

from src.api import crear_app


@pytest.fixture
def cliente():
    return crear_app().test_client()


def cuerpo(a=False, c=False, t=False, m=False):
    return {"accion": a, "ciencia_ficcion": c, "tolera_terror": t, "mayor_edad": m}


def test_salud(cliente):
    assert cliente.get("/api/salud").get_json() == {"estado": "ok"}


def test_pagina_principal(cliente):
    r = cliente.get("/")
    assert r.status_code == 200 and b"Recomendador" in r.data
    r.close()


def test_catalogo(cliente):
    d = cliente.get("/api/catalogo").get_json()
    assert len(d["peliculas"]) == 9
    assert set(d["variables"]) == {"a", "c", "t", "m"}


def test_recomendar_adulto_accion(cliente):
    d = cliente.post("/api/recomendar", json=cuerpo(a=True, m=True)).get_json()
    nombres = [p["nombre"] for p in d["recomendadas"]]
    assert nombres == ["Matrix", "John Wick", "Coco", "Shrek"]
    assert len(d["no_recomendadas"]) == 5
    assert d["recomendadas"][0]["sustitucion"] == "(V ∨ F) ∧ V"


def test_recomendar_menor_de_edad(cliente):
    d = cliente.post("/api/recomendar", json=cuerpo()).get_json()
    assert [p["nombre"] for p in d["recomendadas"]] == ["Toy Story", "Coco", "Shrek"]


def test_recomendar_sin_json(cliente):
    r = cliente.post("/api/recomendar", data="no es json")
    assert r.status_code == 400


def test_recomendar_campos_faltantes(cliente):
    r = cliente.post("/api/recomendar", json={"accion": True})
    assert r.status_code == 400 and "Faltan" in r.get_json()["error"]


def test_recomendar_valores_no_booleanos(cliente):
    datos = cuerpo()
    datos["accion"] = "si"
    r = cliente.post("/api/recomendar", json=datos)
    assert r.status_code == 400 and "true o false" in r.get_json()["error"]


def test_tablas_verdad(cliente):
    d = cliente.get("/api/tablas-verdad").get_json()
    assert [t["clave"] for t in d] == ["y", "o", "no", "implica", "bicond"]
    assert len(d[0]["filas"]) == 4 and len(d[2]["filas"]) == 2


def test_tabla_de_pelicula(cliente):
    d = cliente.get("/api/peliculas/Matrix/tabla-verdad").get_json()
    assert len(d["filas"]) == 16
    assert d["filas"][0] == [False, False, False, False, False]


def test_tabla_de_pelicula_inexistente(cliente):
    assert cliente.get("/api/peliculas/Nada/tabla-verdad").status_code == 404


def test_algebra_booleana(cliente):
    d = cliente.get("/api/algebra-booleana").get_json()
    assert len(d["tablas"]) == 2
    assert all(p["cumple"] for p in d["propiedades"])


def test_recomendar_incluye_explicacion_booleana(cliente):
    d = cliente.post("/api/recomendar", json=cuerpo(a=True, m=True)).get_json()
    matrix = d["recomendadas"][0]
    assert matrix["anillo"]["expresion"] == "((a △ c) △ (a ∧ c)) ∧ m"
    assert matrix["coinciden"] is True
    assert all(p["coinciden"] for p in d["recomendadas"] + d["no_recomendadas"])


def test_tabla_de_pelicula_incluye_resultado_anillo(cliente):
    d = cliente.get("/api/peliculas/Toy Story/tabla-verdad").get_json()
    assert d["resultado_anillo"] == [fila[4] for fila in d["filas"]]


def test_identidades_en_algebra(cliente):
    d = cliente.get("/api/algebra-booleana").get_json()
    assert len(d["identidades"]) == 5 and all(i["cumple"] for i in d["identidades"])
