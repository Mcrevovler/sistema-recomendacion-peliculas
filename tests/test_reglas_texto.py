from itertools import product

import pytest

from src.peliculas import CATALOGO
from src.reglas_texto import FORMULAS, a_texto, evaluar


def test_mismas_peliculas_que_el_catalogo():
    assert set(FORMULAS) == set(CATALOGO)


@pytest.mark.parametrize("nombre", list(CATALOGO))
def test_formula_equivale_a_la_regla_en_16_casos(nombre):
    for a, c, t, m in product([False, True], repeat=4):
        valores = {"a": a, "c": c, "t": t, "m": m}
        esperado = bool(CATALOGO[nombre](a=a, c=c, t=t, m=m))
        assert bool(evaluar(FORMULAS[nombre], valores)) == esperado


def test_texto_de_formulas():
    assert a_texto(FORMULAS["Matrix"]) == "(a ∨ c) ∧ m"
    assert a_texto(FORMULAS["Toy Story"]) == "¬t ∧ ¬m"
    assert a_texto(FORMULAS["Interstellar"]) == "c"


def test_sustitucion_por_valores():
    valores = {"a": False, "c": True, "t": False, "m": True}
    assert a_texto(FORMULAS["Matrix"], valores) == "(F ∨ V) ∧ V"


def test_operadores_condicional_y_bicondicional():
    valores = {"p": True, "q": False}
    assert evaluar(("implica", "p", "q"), valores) is False
    assert evaluar(("bicond", "p", "q"), valores) is False
    assert a_texto(("implica", "p", "q")) == "p → q"
    assert a_texto(("bicond", "p", "q")) == "p ↔ q"
