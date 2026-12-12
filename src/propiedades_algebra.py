"""Verificación exhaustiva de las propiedades del álgebra de Boole.

Reutiliza ``diferencia_simetrica`` y ``conjuncion`` de ``src/algebra_booleana.py``
y comprueba cada propiedad en todos los casos posibles (el conjunto {V, F} es
finito). Son las mismas propiedades que ya prueba ``tests/test_algebra_booleana.py``.
"""
from itertools import product

from src.algebra_booleana import diferencia_simetrica as xor, conjuncion as conj

VALORES = (False, True)

# (nombre, enunciado, número de variables, comprobación)
PROPIEDADES = [
    ("△ es conmutativa", "p △ q = q △ p", 2,
     lambda p, q: xor(p, q) == xor(q, p)),
    ("△ es asociativa", "(p △ q) △ r = p △ (q △ r)", 3,
     lambda p, q, r: xor(xor(p, q), r) == xor(p, xor(q, r))),
    ("F es el neutro de △", "p △ F = p", 1,
     lambda p: xor(p, False) == p),
    ("Cada elemento es su propio inverso", "p △ p = F", 1,
     lambda p: xor(p, p) is False),
    ("∧ es asociativa", "(p ∧ q) ∧ r = p ∧ (q ∧ r)", 3,
     lambda p, q, r: conj(conj(p, q), r) == conj(p, conj(q, r))),
    ("∧ distribuye sobre △", "p ∧ (q △ r) = (p ∧ q) △ (p ∧ r)", 3,
     lambda p, q, r: conj(p, xor(q, r)) == xor(conj(p, q), conj(p, r))),
    ("∧ es idempotente", "p ∧ p = p", 1,
     lambda p: conj(p, p) == p),
    ("V es el neutro de ∧", "p ∧ V = p", 1,
     lambda p: conj(p, True) == p),
]


def verificar_propiedades():
    """Comprueba cada propiedad en todos los casos y devuelve el resultado."""
    resultados = []
    for nombre, enunciado, variables, comprobacion in PROPIEDADES:
        casos = list(product(VALORES, repeat=variables))
        resultados.append({
            "nombre": nombre,
            "enunciado": enunciado,
            "casos": len(casos),
            "cumple": all(comprobacion(*caso) for caso in casos),
        })
    return resultados


def tabla_binaria(operacion):
    """Tabla (p, q, resultado) de una operación binaria, con F antes que V."""
    return [(p, q, operacion(p, q)) for p, q in product(VALORES, repeat=2)]
