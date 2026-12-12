"""Menú e interacción por consola (Parte 5 del plan de trabajo).

Integra las respuestas del usuario con el modelo del informe:

  * Gi  (i = 1..9): «al usuario le gusta el género i»      -> respuestas del usuario
  * gi  (i = 1..9): «la película es del género i»          -> catálogo
  * L: «el usuario quiere una película larga (> 120 min)»  -> respuestas del usuario
  * l: «la película dura más de 120 minutos»               -> catálogo

Regla general (Definición 2):
    Recomendar(x) <=> [ OR_i (Gi AND gi) ] AND (L <-> l)

Reutiliza los módulos del equipo:
  src.logica         operadores y, o, no, implica, bicond
  src.modelo_general regla general, predicados sobre el catálogo y reglas 1-5
  src.tabla_verdad   tablas de verdad de los operadores
  src.recomendador   modo simple de 4 preguntas (a, c, t, m): main()

main() es el recomendador simple de 4 preguntas del plan del grupo;
menu_principal() es el menú completo con el modelo de 9 géneros + duración.

Ejecutar desde la raíz del repositorio:
    python -m src.main
"""
import itertools

from src.logica import y, o, no
from src.modelo_general import (
    N_GENEROS,
    REGLAS,
    coincide_duracion,
    coincide_genero,
    recomendar_catalogo,
    recomendar_general,
    reglas_que_aplican,
)
from src.recomendador import recomendar_peliculas
from src.tabla_verdad import generar_tabla_verdad



def _entrada(prompt=""):
    """input() resuelto al llamar, para que pytest pueda sustituirlo (monkeypatch)."""
    return input(prompt)


def _salida(texto=""):
    """print() resuelto al llamar."""
    print(texto)


# ---------------------------------------------------------------------------
# Datos del dominio (Sección 3.1 del informe)
# ---------------------------------------------------------------------------
GENEROS = [
    "Acción", "Comedia", "Drama", "Terror", "Ciencia ficción",
    "Fantasía", "Romance", "Suspense", "Aventuras",
]
UMBRAL_LARGA = 120  # l = V <=> Duración(x) > 120 minutos

# Catálogo de películas: géneros (numeración 1..9 del informe) y duración.
# Misión Imposible y Titanic reproducen los datos de la Tabla 1 del informe.
PELICULAS = {
    "Misión Imposible":            {"generos": (1, 8, 9), "minutos": 130},
    "Titanic":                     {"generos": (3, 7), "minutos": 195},
    "Mad Max: Furia en el camino": {"generos": (1, 5, 9), "minutos": 120},
    "Rush Hour":                   {"generos": (1, 2), "minutos": 98},
    "Guardianes de la Galaxia":    {"generos": (1, 2, 5, 9), "minutos": 121},
    "John Wick":                   {"generos": (1, 8), "minutos": 101},
    "Matrix":                      {"generos": (1, 5), "minutos": 136},
    "Toy Story":                   {"generos": (2, 9), "minutos": 81},
    "Shrek":                       {"generos": (2, 6, 9), "minutos": 90},
    "Coco":                        {"generos": (2, 6, 9), "minutos": 105},
    "Legalmente Rubia":            {"generos": (2, 7), "minutos": 96},
    "La La Land":                  {"generos": (2, 3, 7), "minutos": 128},
    "Orgullo y Prejuicio":         {"generos": (3, 7), "minutos": 129},
    "El Conjuro":                  {"generos": (4, 8), "minutos": 112},
    "Alien":                       {"generos": (4, 5, 8), "minutos": 117},
    "El Resplandor":               {"generos": (4, 8), "minutos": 146},
    "Interstellar":                {"generos": (3, 5, 9), "minutos": 169},
    "El Señor de los Anillos":     {"generos": (1, 6, 9), "minutos": 178},
}


def vector_generos(indices):
    """Vector de 9 booleanos con True en las posiciones indicadas (base 1)."""
    return [i in indices for i in range(1, N_GENEROS + 1)]


def es_larga(pelicula):
    """Predicado Larga(x): x dura más de 120 minutos."""
    return pelicula["minutos"] > UMBRAL_LARGA


def catalogo_modelo(peliculas=None):
    """Convierte el catálogo al formato {nombre: (g, l)} de modelo_general."""
    peliculas = PELICULAS if peliculas is None else peliculas
    return {nombre: (vector_generos(p["generos"]), es_larga(p))
            for nombre, p in peliculas.items()}


# ---------------------------------------------------------------------------
# Lectura y validación de datos del usuario
# ---------------------------------------------------------------------------
def leer_si_no(pregunta, entrada=_entrada, salida=_salida):
    """Pregunta hasta obtener una respuesta s/n válida. Devuelve True o False."""
    while True:
        texto = entrada(f"{pregunta} (s/n): ").strip().lower()
        if texto in ("s", "si", "sí"):
            return True
        if texto in ("n", "no"):
            return False
        salida("Responde solo s o n.")


def preguntar(texto, entrada=_entrada, salida=_salida):
    """Pregunta s/n y devuelve True/False (nombre usado en el plan del grupo)."""
    return leer_si_no(texto, entrada, salida)


def leer_opcion(rotulo, validas, entrada=_entrada, salida=_salida):
    """Pregunta hasta obtener una opción dentro de `validas` (lista de str)."""
    while True:
        texto = entrada(rotulo).strip()
        if texto in validas:
            return texto
        salida(f"  Opción no válida. Elige una de: {', '.join(validas)}.")


def pedir_preferencias(entrada=_entrada, salida=_salida):
    """Pregunta los 9 géneros y la duración. Devuelve (G, L)."""
    salida("\nResponde con 's' (sí) o 'n' (no).")
    G = [leer_si_no(f"  G{i}. ¿Te gusta {nombre.lower()}?", entrada, salida)
         for i, nombre in enumerate(GENEROS, start=1)]
    L = leer_si_no(f"  L. ¿Quieres una película larga (más de {UMBRAL_LARGA} min)?",
                   entrada, salida)
    return G, L


def describir_preferencias(G, L):
    """Texto legible con las preferencias del usuario."""
    gustos = [GENEROS[i] for i, gi in enumerate(G) if gi]
    generos = ", ".join(gustos) if gustos else "ninguno"
    duracion = "larga" if L else f"corta (≤ {UMBRAL_LARGA} min)"
    return f"Géneros: {generos} | Duración: {duracion}"


def vf(valor):
    """V / F para mostrar valores de verdad."""
    return "V" if valor else "F"


# ---------------------------------------------------------------------------
# Opción 1: recomendación con el modelo general
# ---------------------------------------------------------------------------
def recomendar(G, L, peliculas=None):
    """Lista de (nombre, minutos, reglas específicas que se cumplen)."""
    peliculas = PELICULAS if peliculas is None else peliculas
    modelo = catalogo_modelo(peliculas)
    resultado = []
    for nombre in recomendar_catalogo(G, L, modelo):
        g, l = modelo[nombre]
        resultado.append((nombre, peliculas[nombre]["minutos"],
                          reglas_que_aplican(G, g, L, l)))
    return resultado


def mostrar_recomendaciones(G, L, salida=print, peliculas=None):
    salida("\n" + describir_preferencias(G, L))
    resultado = recomendar(G, L, peliculas)
    if not resultado:
        # ∀x ¬Recomendar(x)
        salida("No hay coincidencias: ninguna película cumple género y duración.")
        return resultado
    salida(f"Se recomiendan {len(resultado)} película(s):")
    for nombre, minutos, reglas in resultado:
        salida(f"  - {nombre} ({minutos} min)")
        for regla in reglas:
            salida(f"      · cumple {regla}")
    return resultado


# ---------------------------------------------------------------------------
# Opción 2: catálogo
# ---------------------------------------------------------------------------
def mostrar_catalogo(salida=print, peliculas=None):
    peliculas = PELICULAS if peliculas is None else peliculas
    salida(f"\nCatálogo M ({len(peliculas)} películas)")
    salida(f"{'Película':<30}{'Min':>5}  {'l':<2} Géneros")
    for nombre, p in peliculas.items():
        generos = ", ".join(f"{i}-{GENEROS[i - 1]}" for i in p["generos"])
        salida(f"{nombre:<30}{p['minutos']:>5}  {vf(es_larga(p)):<2} {generos}")


# ---------------------------------------------------------------------------
# Opción 3: expresiones lógicas de ejemplo (Sección 3.5)
# ---------------------------------------------------------------------------
def evaluar_expresiones(G, L):
    """Evalúa las tres expresiones de la Sección 3.5 con las preferencias dadas."""
    return [
        ("G1 ∧ L  (acción y película larga)", y(G[0], L)),
        ("(G2 ∨ G7) ∧ ¬L  (comedia o romance, película corta)",
         y(o(G[1], G[6]), no(L))),
        ("(G4 ∨ G8) ∧ ¬L  (terror o suspense, película corta)",
         y(o(G[3], G[7]), no(L))),
    ]


# ---------------------------------------------------------------------------
# Opción 4: tablas de verdad
# ---------------------------------------------------------------------------
OPERADORES = {
    "1": ("y", "Conjunción  p ∧ q"),
    "2": ("o", "Disyunción  p ∨ q"),
    "3": ("no", "Negación    ¬p"),
    "4": ("implica", "Condicional p → q"),
    "5": ("bicond", "Bicondicional p ↔ q"),
}


def tabla_pq():
    """Tabla 2 del informe: filas (G1, G2, L, p, G1∨G2, ¬L, q), de V a F."""
    filas = []
    for G1, G2, L in itertools.product([True, False], repeat=3):
        p = y(G1, L)
        disyuncion = o(G1, G2)
        filas.append((G1, G2, L, p, disyuncion, no(L), y(disyuncion, no(L))))
    return filas


def mostrar_tabla_operador(clave, salida=print):
    nombre_funcion, titulo = OPERADORES[clave]
    tabla = generar_tabla_verdad(nombre_funcion)
    salida(f"\n{titulo}")
    if nombre_funcion == "no":
        salida("  p  | ¬p")
        for p, r in tabla:
            salida(f"  {vf(p)}  |  {vf(r)}")
    else:
        salida("  p  q | resultado")
        for p, q, r in tabla:
            salida(f"  {vf(p)}  {vf(q)} |    {vf(r)}")


def mostrar_tabla_pq(salida=print):
    salida("\nTabla 2: p = G1 ∧ L   y   q = (G1 ∨ G2) ∧ ¬L")
    salida("  G1 G2 L | p | G1∨G2 | ¬L | q")
    for G1, G2, L, p, disy, nL, q in tabla_pq():
        salida(f"  {vf(G1)}  {vf(G2)}  {vf(L)} | {vf(p)} |   {vf(disy)}   |  {vf(nL)} | {vf(q)}")


def menu_tablas(entrada=_entrada, salida=_salida):
    salida("\nTablas de verdad")
    for clave, (_, titulo) in OPERADORES.items():
        salida(f"  {clave}. {titulo}")
    salida("  6. Tabla 2 del informe (p y q, 3 proposiciones = 8 filas)")
    salida("  0. Volver")
    opcion = leer_opcion("Elige una tabla: ", ["0", "1", "2", "3", "4", "5", "6"],
                         entrada, salida)
    if opcion == "6":
        mostrar_tabla_pq(salida)
    elif opcion != "0":
        mostrar_tabla_operador(opcion, salida)


# ---------------------------------------------------------------------------
# Opción 5: predicados y verificación de consistencia
# ---------------------------------------------------------------------------
def cuantificadores(peliculas=None):
    """Cuantificadores existenciales de la Sección 3.4 sobre el catálogo."""
    peliculas = PELICULAS if peliculas is None else peliculas
    existe = {f"∃x {nombre}(x)": any(i in p["generos"] for p in peliculas.values())
              for i, nombre in enumerate(GENEROS, start=1)}
    existe["∃x (Terror(x) ∧ Larga(x))"] = any(
        4 in p["generos"] and es_larga(p) for p in peliculas.values())
    return existe


def contradicciones(G, L, peliculas=None):
    """Casos en que una regla específica se cumple pero la general no.

    Debe devolver una lista vacía: toda regla específica implica Recomendar(x).
    """
    modelo = catalogo_modelo(peliculas)
    fallos = []
    for nombre, (g, l) in modelo.items():
        general = recomendar_general(G, g, L, l)
        for regla in reglas_que_aplican(G, g, L, l):
            if not general:
                fallos.append((nombre, regla))
    return fallos


def verificar_proposicion_1():
    """Proposición 1: (Gi ∧ gi) ∧ (L ↔ l) es V en exactamente 2 de 16 filas."""
    verdaderas = sum(
        1 for Gi, gi, L, l in itertools.product([True, False], repeat=4)
        if y(y(Gi, gi), coincide_duracion(L, l)))
    return verdaderas, 16


def mostrar_consistencia(G, L, salida=print, peliculas=None):
    salida("\nVerificación de consistencia y predicados")
    salida(describir_preferencias(G, L))

    salida("\n1) Cuantificadores sobre el catálogo (hay resultados posibles):")
    for expresion, valor in cuantificadores(peliculas).items():
        salida(f"   {expresion:<32} = {vf(valor)}")

    fallos = contradicciones(G, L, peliculas)
    salida("\n2) Reglas específicas 1-5 frente a la regla general:")
    if fallos:
        for nombre, regla in fallos:
            salida(f"   CONTRADICCIÓN: {nombre} cumple «{regla}» pero no la regla general")
    else:
        salida(f"   Sin contradicciones: las {len(REGLAS)} reglas implican Recomendar(x).")

    verdaderas, total = verificar_proposicion_1()
    estado = "se cumple" if verdaderas == 2 else "NO se cumple"
    salida(f"\n3) Proposición 1: {verdaderas} de {total} combinaciones son V ({estado}).")

    n = len(recomendar(G, L, peliculas))
    salida("\n4) ∀x ¬Recomendar(x): "
           + ("V (ninguna película cumple)" if n == 0
              else f"F ({n} película(s) cumplen la regla general)"))


# ---------------------------------------------------------------------------
# Modo simple (a, c, t, m) de src/recomendador.py: es main() según el plan del grupo
# ---------------------------------------------------------------------------
def main(entrada=_entrada, salida=_salida):
    """Recomendador de 4 preguntas (catálogo reducido, src/peliculas.py)."""
    salida("=== Recomendador de películas ===")
    a = preguntar("¿Te gusta la acción?", entrada, salida)
    c = preguntar("¿Te gusta la ciencia ficción?", entrada, salida)
    t = preguntar("¿Toleras el terror?", entrada, salida)
    m = preguntar("¿Eres mayor de 18 años?", entrada, salida)
    resultado = recomendar_peliculas(a, c, t, m)
    if resultado:
        salida("Te recomendamos:")
        for nombre in resultado:
            salida(f" - {nombre}")
    else:
        salida("No hay recomendaciones para tus respuestas.")
    return resultado


# ---------------------------------------------------------------------------
# Bucle principal
# ---------------------------------------------------------------------------
MENU = """
==================================================
  MOTOR DE RECOMENDACIÓN DE PELÍCULAS
  Lógica proposicional y de predicados
==================================================
  1. Obtener recomendaciones
  2. Ver catálogo de películas
  3. Evaluar expresiones lógicas con mis preferencias
  4. Tablas de verdad
  5. Predicados y verificación de consistencia
  6. Recomendador simple de 4 preguntas (a, c, t, m)
  0. Salir"""


def _preferencias_o_pedir(estado, entrada, salida):
    """Reutiliza las preferencias guardadas o las pregunta si aún no existen."""
    if estado.get("preferencias") is None:
        salida("\nAún no has indicado tus preferencias.")
        estado["preferencias"] = pedir_preferencias(entrada, salida)
    return estado["preferencias"]


def menu_principal(entrada=_entrada, salida=_salida):
    """Bucle del menú completo. `entrada` y `salida` son inyectables para las pruebas."""
    estado = {"preferencias": None}
    try:
        while True:
            salida(MENU)
            opcion = leer_opcion("Elige una opción: ",
                                 ["0", "1", "2", "3", "4", "5", "6"], entrada, salida)
            if opcion == "0":
                break
            if opcion == "1":
                estado["preferencias"] = pedir_preferencias(entrada, salida)
                mostrar_recomendaciones(*estado["preferencias"], salida=salida)
            elif opcion == "2":
                mostrar_catalogo(salida)
            elif opcion == "3":
                G, L = _preferencias_o_pedir(estado, entrada, salida)
                salida("\n" + describir_preferencias(G, L))
                for texto, valor in evaluar_expresiones(G, L):
                    salida(f"  {texto} = {vf(valor)}")
            elif opcion == "4":
                menu_tablas(entrada, salida)
            elif opcion == "5":
                G, L = _preferencias_o_pedir(estado, entrada, salida)
                mostrar_consistencia(G, L, salida)
            elif opcion == "6":
                main(entrada, salida)
    except (EOFError, KeyboardInterrupt):
        salida("\nEntrada interrumpida.")
    salida("\nHasta pronto.")


if __name__ == "__main__":  # pragma: no cover
    menu_principal()
