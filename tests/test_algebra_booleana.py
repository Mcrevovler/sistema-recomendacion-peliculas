
from src.algebra_booleana import diferencia_simetrica, conjuncion


def test_diferencia_simetrica_conmutativa():
    for p in [True, False]:
        for q in [True, False]:
            assert diferencia_simetrica(p, q) == diferencia_simetrica(q, p)


def test_diferencia_simetrica_asociativa():
    for p in [True, False]:
        for q in [True, False]:
            for r in [True, False]:
                izquierda = diferencia_simetrica(
                    diferencia_simetrica(p, q), r
                )
                derecha = diferencia_simetrica(
                    p, diferencia_simetrica(q, r)
                )
                assert izquierda == derecha


def test_elemento_neutro():
    for p in [True, False]:
        assert diferencia_simetrica(p, False) == p


def test_cada_elemento_es_su_propio_inverso():
    for p in [True, False]:
        assert diferencia_simetrica(p, p) is False


def test_conjuncion_asociativa():
    for p in [True, False]:
        for q in [True, False]:
            for r in [True, False]:
                izquierda = conjuncion(conjuncion(p, q), r)
                derecha = conjuncion(p, conjuncion(q, r))
                assert izquierda == derecha


def test_distributividad():
    for p in [True, False]:
        for q in [True, False]:
            for r in [True, False]:
                izquierda = conjuncion(
                    p, diferencia_simetrica(q, r)
                )
                derecha = diferencia_simetrica(
                    conjuncion(p, q),
                    conjuncion(p, r)
                )
                assert izquierda == derecha


def test_conjuncion_idempotente():
    for p in [True, False]:
        assert conjuncion(p, p) == p



def test_neutro_multiplicativo():
    for p in [True, False]:
        assert conjuncion(p, True) == p