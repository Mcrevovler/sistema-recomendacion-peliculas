from itertools import product

import pytest

from src.algebra_reglas import (
    ORDEN, a_anillo, anillo_a_texto, evaluar_anillo, evaluar_polinomio, explicar,
    forma_polinomica, pasos, polinomio_a_texto, resultados_anillo,
    verificar_identidades,
)
from src.peliculas import CATALOGO
from src.reglas_texto import FORMULAS, evaluar, a_texto

COMBINACIONES = [dict(zip(ORDEN, f)) for f in product((False, True), repeat=4)]


def test_identidades_se_cumplen():
    resultados = verificar_identidades()
    assert len(resultados) == 5
    assert all(r["cumple"] for r in resultados)


@pytest.mark.parametrize("nombre", list(CATALOGO))
def test_anillo_y_polinomio_equivalen_a_la_regla(nombre):
    anillo = a_anillo(FORMULAS[nombre])
    monomios = forma_polinomica(FORMULAS[nombre])
    for valores in COMBINACIONES:
        esperado = bool(CATALOGO[nombre](**valores))
        assert evaluar_anillo(anillo, valores) == esperado
        assert evaluar_polinomio(monomios, valores) == esperado
    assert resultados_anillo(nombre) == [
        bool(CATALOGO[nombre](**v)) for v in COMBINACIONES]


def test_traduccion_de_operadores():
    assert anillo_a_texto(a_anillo(("no", "t"))) == "t △ V"
    assert anillo_a_texto(a_anillo(("o", "a", "c"))) == "(a △ c) △ (a ∧ c)"
    assert anillo_a_texto(a_anillo(("bicond", "p", "q"))) == "(p △ q) △ V"
    for valores in product((False, True), repeat=2):
        v = dict(zip("pq", valores))
        for op in ("y", "o", "implica", "bicond"):
            f = (op, "p", "q")
            assert evaluar_anillo(a_anillo(f), v) == evaluar(f, v)


def test_operador_invalido():
    with pytest.raises(ValueError):
        a_anillo(("xyz", "a", "c"))


def test_polinomios_conocidos():
    assert polinomio_a_texto(forma_polinomica(FORMULAS["Matrix"])) == "(a ∧ m) △ (c ∧ m) △ (a ∧ c ∧ m)"
    assert polinomio_a_texto(forma_polinomica(FORMULAS["Toy Story"])) == "V △ t △ m △ (t ∧ m)"
    assert polinomio_a_texto(forma_polinomica(FORMULAS["Coco"])) == "V △ t"
    assert polinomio_a_texto(forma_polinomica(FORMULAS["Alien"])) == "c ∧ t ∧ m"
    assert polinomio_a_texto(forma_polinomica(FORMULAS["Interstellar"])) == "c"
    assert polinomio_a_texto([]) == "F"
    assert polinomio_a_texto([("a", "c")]) == "a ∧ c"


def test_pasos_de_matrix():
    valores = {"a": True, "c": False, "t": False, "m": True}
    lista = pasos(FORMULAS["Matrix"], valores, evaluar, a_texto)
    assert [p["expresion"] for p in lista] == ["a ∨ c", "(a ∨ c) ∧ m"]
    assert [p["valor"] for p in lista] == [True, True]
    assert lista[0]["sustituida"] == "V ∨ F"


def test_explicar():
    valores = {"a": False, "c": True, "t": False, "m": True}
    e = explicar("Matrix", valores)
    assert e["se_recomienda"] is True and e["coinciden"] is True
    assert e["anillo"]["identidades"] == ["Disyunción", "Conjunción"]
    assert e["anillo"]["sustitucion"] == "((F △ V) △ (F ∧ V)) ∧ V"
    assert explicar("Interstellar", valores)["anillo"]["identidades"] == []


def test_explicar_todas_coinciden():
    for nombre in CATALOGO:
        for valores in COMBINACIONES:
            assert explicar(nombre, valores)["coinciden"]
