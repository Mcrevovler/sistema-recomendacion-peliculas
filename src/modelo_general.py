"""Modelo general del anteproyecto (secciones 3.1 y 6.3).

Variables:
  G = [G1..G9]  preferencias de género del usuario
  g = [g1..g9]  géneros de la película
  L             el usuario quiere una película larga (> 120 min)
  l             la película dura más de 120 minutos

Regla general:
  Recomendar(p) <=> [ OR_i (Gi AND gi) ] AND (L <-> l)
"""
from functools import reduce

from src.logica import y, o, bicond

N_GENEROS = 9


def _validar(G, g):
    if len(G) != N_GENEROS or len(g) != N_GENEROS:
        raise ValueError(f"Se esperan {N_GENEROS} valores de género en G y en g")


def coincide_genero(G, g):
    """OR_i (Gi AND gi): coincide al menos un género preferido."""
    _validar(G, g)
    return reduce(o, (y(Gi, gi) for Gi, gi in zip(G, g)), False)


def coincide_duracion(L, l):
    """(L AND l) OR (NOT L AND NOT l), equivalente a L <-> l."""
    return bicond(L, l)


def recomendar_general(G, g, L, l):
    """Regla general de recomendación para una película."""
    return y(coincide_genero(G, g), coincide_duracion(L, l))


def recomendar_catalogo(G, L, catalogo):
    """Regla con predicados: para todo x en M, si cumple la regla, se recomienda.

    catalogo: dict {nombre: (g, l)}
    """
    return [nombre for nombre, (g, l) in catalogo.items()
            if recomendar_general(G, g, L, l)]


# ---------------------------------------------------------------------------
# Reglas específicas del anteproyecto (sección 3.2).
# Las Reglas 4 y 5 incluyen (L <-> l) para ser consistentes con la regla
# general: así, toda regla específica implica Recomendar(p).
# ---------------------------------------------------------------------------
def regla_1(G, g, L, l):
    """(G1 ∧ g1) ∧ L ∧ l -> acción larga."""
    return y(y(G[0], g[0]), y(L, l))


def regla_2(G, g, L, l):
    """(G2 ∧ g2) ∧ ¬L ∧ ¬l -> comedia corta."""
    return y(y(G[1], g[1]), y(not L, not l))


def regla_3(G, g, L, l):
    """(G7 ∧ g7) ∧ L ∧ l -> romance largo."""
    return y(y(G[6], g[6]), y(L, l))


def regla_4(G, g, L, l):
    """(G1 ∧ G2) ∧ (g1 ∧ g2) ∧ (L <-> l) -> acción-comedia."""
    return y(y(y(G[0], G[1]), y(g[0], g[1])), bicond(L, l))


def regla_5(G, g, L, l):
    """(G5 ∧ G9) ∧ (g5 ∧ g9) ∧ (L <-> l) -> ciencia ficción con aventuras."""
    return y(y(y(G[4], G[8]), y(g[4], g[8])), bicond(L, l))


REGLAS = {
    "Regla 1: acción larga": regla_1,
    "Regla 2: comedia corta": regla_2,
    "Regla 3: romance largo": regla_3,
    "Regla 4: acción-comedia": regla_4,
    "Regla 5: ciencia ficción con aventuras": regla_5,
}


def reglas_que_aplican(G, g, L, l):
    """Nombres de las reglas específicas que se cumplen para una película."""
    return [nombre for nombre, regla in REGLAS.items() if regla(G, g, L, l)]
