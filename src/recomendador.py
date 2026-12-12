
from .peliculas import CATALOGO

def recomendar_peliculas(a, c, t, m):
    """
    Recomienda películas según las preferencias del usuario.
    """

    recomendaciones = []

    for pelicula, regla in CATALOGO.items():
        if regla(a, c, t, m):
            recomendaciones.append(pelicula)

    return recomendaciones


def recomendar(a, c, t, m):
    """Devuelve las películas que cumplen las preferencias indicadas."""
    return recomendar_peliculas(a, c, t, m)