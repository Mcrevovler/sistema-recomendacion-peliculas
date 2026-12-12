from itertools import product

from src.recomendador import recomendar

# Resultado esperado escrito a mano (no calculado con el catálogo)
CASOS = {
    (False, False, False, False): ["Toy Story", "Coco", "Shrek"],
    (False, True, False, True): ["Matrix", "Interstellar", "Coco", "Shrek"],
    (True, True, True, True): ["Matrix", "El Conjuro", "Avengers", "John Wick", "Alien", "Interstellar"],
    (True, False, False, True): ["Matrix", "John Wick", "Coco", "Shrek"],
    (False, False, True, False): [],
}


def test_casos_conocidos():
    for (a, c, t, m), esperado in CASOS.items():
        assert recomendar(a, c, t, m) == esperado


def test_siempre_devuelve_nombres_del_catalogo():
    from src.peliculas import CATALOGO
    for a, c, t, m in product([False, True], repeat=4):
        assert set(recomendar(a, c, t, m)) <= set(CATALOGO)


def test_menor_de_edad_no_recibe_peliculas_para_mayores():
    for a, c, t in product([False, True], repeat=3):
        r = recomendar(a, c, t, False)
        for nombre in ("Matrix", "El Conjuro", "John Wick", "Alien"):
            assert nombre not in r
