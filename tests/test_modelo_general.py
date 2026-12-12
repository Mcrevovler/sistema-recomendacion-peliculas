import itertools
import pytest

from src.modelo_general import (
    coincide_genero, coincide_duracion, recomendar_general, recomendar_catalogo,
)


def vec(*indices):
    """Vector de 9 booleanos con True en las posiciones indicadas (base 1)."""
    return [i in indices for i in range(1, 10)]


MISION_IMPOSIBLE = (vec(1, 8, 9), True)   # g1, g8, g9 verdaderas; l = V
TITANIC = (vec(3, 7), True)               # g3, g7 verdaderas; l = V


def test_ejemplo_4_se_recomienda():
    g, l = MISION_IMPOSIBLE
    assert recomendar_general(vec(1), g, True, l) is True


def test_ejemplo_5_genero_no_coincide():
    g, l = MISION_IMPOSIBLE
    assert recomendar_general(vec(2), g, False, l) is False


def test_ejemplo_6_duracion_no_coincide():
    g, l = TITANIC
    assert coincide_genero(vec(7), g) is True
    assert coincide_duracion(False, l) is False
    assert recomendar_general(vec(7), g, False, l) is False


def test_tabla_5_2_dos_filas_recomendadas():
    filas = [(G, g, L, l) for G, g, L, l in itertools.product([True, False], repeat=4)
             if recomendar_general([G] + [False] * 8, [g] + [False] * 8, L, l)]
    assert filas == [(True, True, True, True), (True, True, False, False)]


def test_duracion_expandida_equivale_a_bicondicional():
    for L, l in itertools.product([True, False], repeat=2):
        expandida = (L and l) or ((not L) and (not l))
        assert coincide_duracion(L, l) == expandida


def test_usuarios_que_reciben_mision_imposible():
    g, l = MISION_IMPOSIBLE
    total = sum(recomendar_general(list(G), g, L, l)
                for G in itertools.product([True, False], repeat=9)
                for L in [True, False])
    assert total == 448   # (2^9 - 2^6) usuarios con algún género y L = V


def test_catalogo_vacio():
    assert recomendar_catalogo(vec(1), True, {}) == []


def test_catalogo_con_varias_peliculas():
    catalogo = {"Misión Imposible": MISION_IMPOSIBLE, "Titanic": TITANIC}
    assert recomendar_catalogo(vec(1), True, catalogo) == ["Misión Imposible"]
    assert recomendar_catalogo(vec(1, 7), True, catalogo) == ["Misión Imposible", "Titanic"]
    assert recomendar_catalogo(vec(2), True, catalogo) == []


def test_longitud_invalida():
    with pytest.raises(ValueError):
        recomendar_general([True] * 8, [True] * 9, True, True)


# ---------------------------------------------------------------------------
# Reglas específicas 1-5: cada una implica la regla general (consistencia)
# ---------------------------------------------------------------------------
from src.modelo_general import (
    regla_1, regla_2, regla_3, regla_4, regla_5, REGLAS, reglas_que_aplican,
)


def _asignaciones(indices_G, indices_g):
    """Recorre todas las combinaciones de las variables relevantes; el resto va
    todo en False o todo en True (la regla general es monótona en ellas)."""
    for relleno in (False, True):
        for valores in itertools.product([True, False], repeat=len(indices_G) * 2 + 2):
            G = [relleno] * 9
            g = [relleno] * 9
            for k, i in enumerate(indices_G):
                G[i] = valores[k]
            for k, i in enumerate(indices_g):
                g[i] = valores[len(indices_G) + k]
            yield G, g, valores[-2], valores[-1]


@pytest.mark.parametrize("nombre,regla,idx", [
    ("Regla 1", regla_1, [0]),
    ("Regla 2", regla_2, [1]),
    ("Regla 3", regla_3, [6]),
    ("Regla 4", regla_4, [0, 1]),
    ("Regla 5", regla_5, [4, 8]),
])
def test_regla_especifica_implica_regla_general(nombre, regla, idx):
    for G, g, L, l in _asignaciones(idx, idx):
        if regla(G, g, L, l):
            assert recomendar_general(G, g, L, l) is True


def test_regla_4_no_recomienda_si_la_duracion_no_coincide():
    """Contraejemplo que motivó la corrección: L = V y l = F."""
    G, g = vec(1, 2), vec(1, 2)
    assert regla_4(G, g, True, False) is False
    assert regla_4(G, g, True, True) is True
    assert regla_4(G, g, False, False) is True


def test_regla_5_no_recomienda_si_la_duracion_no_coincide():
    G, g = vec(5, 9), vec(5, 9)
    assert regla_5(G, g, True, False) is False
    assert regla_5(G, g, False, False) is True


def test_reglas_que_aplican():
    g = vec(1, 2)
    assert reglas_que_aplican(vec(1, 2), g, True, True) == [
        "Regla 1: acción larga", "Regla 4: acción-comedia"]
    assert reglas_que_aplican(vec(1, 2), g, False, False) == [
        "Regla 2: comedia corta", "Regla 4: acción-comedia"]
    assert reglas_que_aplican(vec(3), g, True, True) == []
    assert len(REGLAS) == 5
