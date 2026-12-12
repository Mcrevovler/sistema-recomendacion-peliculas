"""Verifica el catálogo reducido (src/peliculas.py) sobre las 2^4 = 16
interpretaciones de (a, c, t, m), comparándolo con un oráculo independiente
escrito con los operadores nativos de Python (and, or, not), sin usar logica.py.

Ejecutar desde la raíz del repositorio:
    python verificacion_catalogo_reducido.py
"""
import itertools

from src.peliculas import CATALOGO
from src.recomendador import recomendar_peliculas

ORACULO = {
    "Matrix":       lambda a, c, t, m: (a or c) and m,
    "Toy Story":    lambda a, c, t, m: (not t) and (not m),
    "El Conjuro":   lambda a, c, t, m: t and m,
    "Avengers":     lambda a, c, t, m: a and c,
    "John Wick":    lambda a, c, t, m: a and m,
    "Alien":        lambda a, c, t, m: c and t and m,
    "Interstellar": lambda a, c, t, m: c,
    "Coco":         lambda a, c, t, m: not t,
    "Shrek":        lambda a, c, t, m: not t,
}

discrepancias = 0
frecuencia = {nombre: 0 for nombre in CATALOGO}
coco_igual_shrek = True
alien_implica_interstellar = True
matrix_distributiva = True

print("Tabla 2. Verificación exhaustiva de las 16 interpretaciones")
print(f"{'a c t m':<9} {'N.º':>3}  {'Películas recomendadas':<50} Coincide")
for a, c, t, m in itertools.product([0, 1], repeat=4):
    ia, ic, it, im = bool(a), bool(c), bool(t), bool(m)
    obtenido = recomendar_peliculas(ia, ic, it, im)
    esperado = [n for n, f in ORACULO.items() if f(ia, ic, it, im)]
    coincide = obtenido == esperado
    discrepancias += not coincide
    for n in obtenido:
        frecuencia[n] += 1
    coco_igual_shrek &= ("Coco" in obtenido) == ("Shrek" in obtenido)
    alien_implica_interstellar &= ("Alien" not in obtenido) or ("Interstellar" in obtenido)
    matrix_distributiva &= CATALOGO["Matrix"](ia, ic, it, im) == ((ia and im) or (ic and im))
    lista = ", ".join(obtenido) if obtenido else "(ninguna)"
    print(f"{a} {c} {t} {m:<5} {len(obtenido):>3}  {lista:<50} {'Sí' if coincide else 'NO'}")

print(f"\nInterpretaciones que coinciden con el oráculo: {16 - discrepancias} de 16 "
      f"({discrepancias} discrepancias)")
print("Frecuencia por película (de 16):", frecuencia)
print("Coco y Shrek equivalentes:", coco_igual_shrek)
print("Alien implica Interstellar:", alien_implica_interstellar)
print("Matrix: (a∨c)∧m ≡ (a∧m)∨(c∧m):", matrix_distributiva)
