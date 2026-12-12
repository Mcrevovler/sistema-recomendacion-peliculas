"""Compara el CÓDIGO del repo (src/modelo_general.py) con una referencia
independiente (operadores nativos de Python) sobre las 2^20 asignaciones.
Ejecutar desde la raíz del repo: python verificacion_codigo_vs_modelo.py"""
import time
from src.modelo_general import recomendar_general, regla_1, regla_2, regla_3, regla_4, regla_5

def ref(G, g, L, l):
    return any(a and b for a, b in zip(G, g)) and (L == l)

REF_REGLAS = {
    "Regla 1": (regla_1, lambda G,g,L,l: G[0] and g[0] and L and l),
    "Regla 2": (regla_2, lambda G,g,L,l: G[1] and g[1] and (not L) and (not l)),
    "Regla 3": (regla_3, lambda G,g,L,l: G[6] and g[6] and L and l),
    "Regla 4": (regla_4, lambda G,g,L,l: G[0] and G[1] and g[0] and g[1] and (L == l)),
    "Regla 5": (regla_5, lambda G,g,L,l: G[4] and G[8] and g[4] and g[8] and (L == l)),
}
t0 = time.perf_counter()
disc = 0; verdaderas = 0
disc_r = {k: 0 for k in REF_REGLAS}; viol = {k: 0 for k in REF_REGLAS}
for bits in range(2**20):
    b = [(bits >> k) & 1 == 1 for k in range(20)]
    G, g, L, l = b[:9], b[9:18], b[18], b[19]
    codigo = recomendar_general(G, g, L, l); esperado = ref(G, g, L, l)
    disc += (codigo != esperado); verdaderas += esperado
    for k, (fn, fref) in REF_REGLAS.items():
        r = fn(G, g, L, l)
        disc_r[k] += (r != bool(fref(G, g, L, l)))
        viol[k] += (r and not codigo)
print(f"Asignaciones: {2**20} | discrepancias código vs referencia (regla general): {disc}")
print(f"Asignaciones con Recomendar = V: {verdaderas} (fórmula 2*(4^9-3^9) = {2*(4**9-3**9)})")
for k in REF_REGLAS:
    print(f"{k}: discrepancias vs referencia = {disc_r[k]} | veces que se cumple sin implicar Recomendar = {viol[k]}")
print(f"Tiempo: {time.perf_counter()-t0:.1f} s")
