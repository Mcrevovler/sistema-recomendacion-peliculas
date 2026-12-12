"""Álgebra de Boole aplicada a las reglas del catálogo.

Cada regla de ``src/peliculas.py`` (y su fórmula en ``src/reglas_texto.py``) se
traduce al anillo booleano ({F, V}, △, ∧), donde la suma es la diferencia
simétrica y el producto es la conjunción (``src/algebra_booleana.py``).
La traducción usa solo identidades que se verifican exhaustivamente aquí
(``verificar_identidades``), de modo que la regla original no cambia: solo se
escribe con otras operaciones. Las pruebas comprueban que ambas formas dan el
mismo resultado que ``CATALOGO`` en las 16 combinaciones.

Los árboles del anillo usan: variable ("a"...), la constante "V", o tuplas
("xor", x, y) y ("and", x, y).
"""
from itertools import product

from src.algebra_booleana import conjuncion as conj
from src.algebra_booleana import diferencia_simetrica as xor
from src.logica import bicond, implica, no, o, y
from src.peliculas import CATALOGO
from src.reglas_texto import FORMULAS, VARIABLES, a_texto, evaluar

ORDEN = ("a", "c", "t", "m")  # mismo orden que los argumentos de CATALOGO

# (nombre, enunciado, nº de variables, comprobación con las operaciones de lógica y del anillo)
IDENTIDADES = [
    ("Negación", "¬p = p △ V", 1,
     lambda p: no(p) == xor(p, True)),
    ("Disyunción", "p ∨ q = (p △ q) △ (p ∧ q)", 2,
     lambda p, q: o(p, q) == xor(xor(p, q), conj(p, q))),
    ("Condicional", "p → q = (V △ p) △ (p ∧ q)", 2,
     lambda p, q: implica(p, q) == xor(xor(True, p), conj(p, q))),
    ("Bicondicional", "p ↔ q = (p △ q) △ V", 2,
     lambda p, q: bicond(p, q) == xor(xor(p, q), True)),
    ("Conjunción", "p ∧ q = p ∧ q (es el producto del anillo)", 2,
     lambda p, q: y(p, q) == conj(p, q)),
]

# Identidad que justifica cada operador al traducir una regla
IDENTIDAD_DE = {"no": "Negación", "o": "Disyunción", "implica": "Condicional",
                "bicond": "Bicondicional", "y": "Conjunción"}


def verificar_identidades():
    resultados = []
    for nombre, enunciado, n, comprobacion in IDENTIDADES:
        casos = list(product((False, True), repeat=n))
        resultados.append({
            "nombre": nombre, "enunciado": enunciado, "casos": len(casos),
            "cumple": all(comprobacion(*c) for c in casos),
        })
    return resultados


def a_anillo(formula):
    """Traduce una fórmula lógica a un árbol del anillo booleano."""
    if isinstance(formula, str):
        return formula
    operador, *args = formula
    if operador == "implica":
        return a_anillo(("o", ("no", args[0]), args[1]))
    t = [a_anillo(x) for x in args]
    if operador == "y":
        return ("and", t[0], t[1])
    if operador == "no":
        return ("xor", t[0], "V")
    if operador == "o":
        return ("xor", ("xor", t[0], t[1]), ("and", t[0], t[1]))
    if operador == "bicond":
        return ("xor", ("xor", t[0], t[1]), "V")
    raise ValueError("Operador no válido")


def evaluar_anillo(arbol, valores):
    if arbol == "V":
        return True
    if isinstance(arbol, str):
        return valores[arbol]
    operacion, izq, der = arbol
    f = xor if operacion == "xor" else conj
    return f(evaluar_anillo(izq, valores), evaluar_anillo(der, valores))


def anillo_a_texto(arbol, valores=None, raiz=True):
    if isinstance(arbol, str):
        if arbol == "V":
            return "V"
        return arbol if valores is None else ("V" if valores[arbol] else "F")
    operacion, izq, der = arbol
    simbolo = "△" if operacion == "xor" else "∧"
    texto = (f"{anillo_a_texto(izq, valores, False)} {simbolo} "
             f"{anillo_a_texto(der, valores, False)}")
    return texto if raiz else f"({texto})"


def _subexpresiones(arbol, acumulado):
    if isinstance(arbol, str):
        return acumulado
    for hijo in arbol[1:]:
        _subexpresiones(hijo, acumulado)
    if arbol not in acumulado:
        acumulado.append(arbol)
    return acumulado


def pasos(arbol, valores, evaluador, texto):
    """Subexpresiones en orden de cálculo (de dentro hacia fuera)."""
    return [
        {"expresion": texto(sub, None), "sustituida": texto(sub, valores),
         "valor": bool(evaluador(sub, valores))}
        for sub in _subexpresiones(arbol, [])
    ]


def forma_polinomica(formula):
    """Forma normal algebraica (suma de productos con △ y ∧) de una regla.

    Se obtiene de la tabla de verdad de la propia fórmula con la transformada
    de Möbius sobre {F, V}: el coeficiente de cada monomio es la △ de los
    valores de la fórmula en los subconjuntos de sus variables.
    """
    variables = [v for v in ORDEN if v in _variables(formula)]
    monomios = []
    for k in range(len(variables) + 1):
        for subconjunto in _combinaciones(variables, k):
            coef = False
            for sub in _partes(subconjunto):
                valores = {v: (v in sub) for v in variables}
                coef = xor(coef, bool(evaluar(formula, valores)))
            if coef:
                monomios.append(subconjunto)
    return monomios


def _variables(formula):
    if isinstance(formula, str):
        return {formula}
    return set().union(*[_variables(x) for x in formula[1:]])


def _combinaciones(lista, k):
    from itertools import combinations
    return list(combinations(lista, k))


def _partes(subconjunto):
    for k in range(len(subconjunto) + 1):
        yield from _combinaciones(subconjunto, k)


def polinomio_a_texto(monomios):
    if not monomios:
        return "F"
    def termino(m):
        if not m:
            return "V"
        texto = " ∧ ".join(m)
        return f"({texto})" if len(m) > 1 and len(monomios) > 1 else texto
    return " △ ".join(termino(m) for m in monomios)


def evaluar_polinomio(monomios, valores):
    total = False
    for monomio in monomios:
        producto = True
        for v in monomio:
            producto = conj(producto, valores[v])
        total = xor(total, producto)
    return total


def explicar(nombre, valores):
    """Explicación completa de una película con los valores dados {"a":..}."""
    formula = FORMULAS[nombre]
    anillo = a_anillo(formula)
    monomios = forma_polinomica(formula)
    logica = bool(evaluar(formula, valores))
    en_anillo = bool(evaluar_anillo(anillo, valores))
    en_polinomio = bool(evaluar_polinomio(monomios, valores))
    catalogo = bool(CATALOGO[nombre](**valores))
    operadores = sorted(_operadores(formula), key=list(IDENTIDAD_DE).index)
    return {
        "nombre": nombre,
        "se_recomienda": logica,
        "formula": a_texto(formula),
        "sustitucion": a_texto(formula, valores),
        "pasos_logica": pasos(
            formula, valores, evaluar,
            lambda sub, v: a_texto(sub, v)),
        "anillo": {
            "expresion": anillo_a_texto(anillo),
            "sustitucion": anillo_a_texto(anillo, valores),
            "pasos": pasos(anillo, valores, evaluar_anillo,
                           lambda sub, v: anillo_a_texto(sub, v)),
            "polinomio": polinomio_a_texto(monomios),
            "identidades": [IDENTIDAD_DE[op] for op in operadores],
        },
        "coinciden": logica == en_anillo == en_polinomio == catalogo,
    }


def _operadores(formula):
    if isinstance(formula, str):
        return set()
    return {formula[0]}.union(*[_operadores(x) for x in formula[1:]])


def resultados_anillo(nombre):
    """Resultado de la forma en anillo en las 16 filas (orden FFFF ... VVVV)."""
    anillo = a_anillo(FORMULAS[nombre])
    return [bool(evaluar_anillo(anillo, dict(zip(ORDEN, fila))))
            for fila in product((False, True), repeat=4)]
