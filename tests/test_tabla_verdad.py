#Prueba	Resultado esperado
#Conjunción	Solo verdadero si ambos son verdaderos.
#Disyunción	Verdadero si al menos uno es verdadero.
#Negación	Invierte el valor.
#Implicación	Falsa únicamente cuando V → F.
#Bicondicional	Verdadera cuando ambos valores coinciden.
#Tautología	Todas las filas verdaderas.
#Contradicción	Todas las filas falsas.

import pytest
from src.tabla_verdad import generar_tabla_verdad


def test_tabla_operacion_y():
    assert generar_tabla_verdad("y") == [
        (False, False, False),
        (False, True, False),
        (True, False, False),
        (True, True, True)
    ]


def test_tabla_operacion_o():
    assert generar_tabla_verdad("o") == [
        (False, False, False),
        (False, True, True),
        (True, False, True),
        (True, True, True)
    ]


def test_tabla_operacion_no():
    assert generar_tabla_verdad("no") == [
        (False, True),
        (True, False)
    ]


def test_tabla_operacion_implica():
    assert generar_tabla_verdad("implica") == [
        (False, False, True),
        (False, True, True),
        (True, False, False),
        (True, True, True)
    ]


def test_tabla_operacion_bicond():
    assert generar_tabla_verdad("bicond") == [
        (False, False, True),
        (False, True, False),
        (True, False, False),
        (True, True, True)
    ]


def test_operacion_no_valida():
    with pytest.raises(ValueError):
        generar_tabla_verdad("xor")
