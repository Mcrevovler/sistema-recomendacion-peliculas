from src.algebra_booleana import conjuncion, diferencia_simetrica
from src.propiedades_algebra import PROPIEDADES, tabla_binaria, verificar_propiedades


def test_todas_las_propiedades_se_cumplen():
    resultados = verificar_propiedades()
    assert len(resultados) == len(PROPIEDADES) == 8
    assert all(r["cumple"] for r in resultados)


def test_cantidad_de_casos():
    casos = {r["nombre"]: r["casos"] for r in verificar_propiedades()}
    assert casos["△ es conmutativa"] == 4
    assert casos["△ es asociativa"] == 8
    assert casos["V es el neutro de ∧"] == 2


def test_tabla_binaria_orden_y_valores():
    assert tabla_binaria(diferencia_simetrica) == [
        (False, False, False), (False, True, True), (True, False, True), (True, True, False)]
    assert tabla_binaria(conjuncion)[-1] == (True, True, True)
