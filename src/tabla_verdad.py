
from .logica import y, o, no, implica, bicond


def generar_tabla_verdad(operacion):
    """
    Genera la tabla de verdad de una operación lógica.

    Operaciones disponibles:
    y, o, no, implica, bicond.
    """

    operaciones = {
        "y": y,
        "o": o,
        "no": no,
        "implica": implica,
        "bicond": bicond
    }

    if operacion not in operaciones:
        raise ValueError("Operación lógica no válida")

    funcion = operaciones[operacion]

    valores = [False, True]
    tabla = []

    if operacion == "no":
        for p in valores:
            tabla.append((p, funcion(p)))
    else:
        for p in valores:
            for q in valores:
                tabla.append((p, q, funcion(p, q)))

    return tabla
