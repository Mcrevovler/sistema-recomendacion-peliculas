"""Fórmulas legibles del catálogo.

Cada regla de ``src/peliculas.py`` se describe aquí como un árbol: una variable
("a", "c", "t", "m") o una tupla (operador, argumentos...). El árbol se evalúa
con las funciones de ``src/logica.py`` y las pruebas comprueban que da el mismo
resultado que ``CATALOGO`` en las 16 combinaciones posibles. Así, la fórmula que
muestra la aplicación siempre coincide con la regla real.
"""
from src.logica import y, o, no, implica, bicond

OPERADORES = {"y": y, "o": o, "no": no, "implica": implica, "bicond": bicond}
SIMBOLOS = {"y": "∧", "o": "∨", "implica": "→", "bicond": "↔"}

# Proposiciones (mismas que el comentario de src/peliculas.py)
VARIABLES = {
    "a": "Le gusta la acción",
    "c": "Le gusta la ciencia ficción",
    "t": "Tolera el terror",
    "m": "Es mayor de edad",
}

FORMULAS = {
    "Matrix": ("y", ("o", "a", "c"), "m"),
    "Toy Story": ("y", ("no", "t"), ("no", "m")),
    "El Conjuro": ("y", "t", "m"),
    "Avengers": ("y", "a", "c"),
    "John Wick": ("y", "a", "m"),
    "Alien": ("y", ("y", "c", "t"), "m"),
    "Interstellar": "c",
    "Coco": ("no", "t"),
    "Shrek": ("no", "t"),
}


def evaluar(formula, valores):
    """Evalúa una fórmula con un diccionario {"a": bool, "c": bool, ...}."""
    if isinstance(formula, str):
        return valores[formula]
    operador, *argumentos = formula
    return OPERADORES[operador](*[evaluar(arg, valores) for arg in argumentos])


def a_texto(formula, valores=None, raiz=True):
    """Devuelve la fórmula como texto. Si se dan valores, sustituye cada
    variable por V o F (por ejemplo "(F ∨ V) ∧ V")."""
    if isinstance(formula, str):
        if valores is None:
            return formula
        return "V" if valores[formula] else "F"
    operador, *argumentos = formula
    if operador == "no":
        return "¬" + a_texto(argumentos[0], valores, raiz=False)
    izquierda = a_texto(argumentos[0], valores, raiz=False)
    derecha = a_texto(argumentos[1], valores, raiz=False)
    texto = f"{izquierda} {SIMBOLOS[operador]} {derecha}"
    return texto if raiz else f"({texto})"
