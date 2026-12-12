
from src.peliculas import CATALOGO

def test_catalogo_tiene_9_peliculas():
    assert len(CATALOGO) == 9

def test_todas_las_reglas_devuelven_booleano():
    for nombre, regla in CATALOGO.items():
        assert isinstance(regla(True, False, True, False), bool), nombre

def test_matrix_requiere_mayor_de_edad():
    assert CATALOGO["Matrix"](True, True, False, True) is True
    assert CATALOGO["Matrix"](True, True, False, False) is False

def test_el_conjuro_solo_terror_y_mayor():
    assert CATALOGO["El Conjuro"](False, False, True, True) is True
    assert CATALOGO["El Conjuro"](False, False, True, False) is False

def test_toy_story_para_menor_sin_terror():
    assert CATALOGO["Toy Story"](False, False, False, False) is True
    assert CATALOGO["Toy Story"](False, False, False, True) is False

def test_coco_y_shrek_tienen_la_misma_regla():
    for t in (True, False):
        assert CATALOGO["Coco"](False, False, t, False) == CATALOGO["Shrek"](False, False, t, False)
