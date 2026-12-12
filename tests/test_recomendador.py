
from src.recomendador import recomendar_peliculas

def test_recomienda_peliculas():
    resultado = recomendar_peliculas(
        True, False, False, True
    )

    assert "Matrix" in resultado
    assert "John Wick" in resultado

def test_no_recomienda_peliculas():
    resultado = recomendar_peliculas(
        False, False, True, False
    )

    assert resultado == []

def test_excluye_peliculas_por_edad():
    resultado = recomendar_peliculas(
        False, False, True, False
    )

    assert "Matrix" not in resultado
    assert "John Wick" not in resultado
    assert "El Conjuro" not in resultado

def test_recomienda_segun_preferencias():
    resultado = recomendar_peliculas(
        False, True, False, False
    )

    assert "Interstellar" in resultado
    assert "Toy Story" in resultado
