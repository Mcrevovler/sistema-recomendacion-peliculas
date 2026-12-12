"""Experimento de rendimiento de la Sección 6.

Mide el tiempo de recomendar_peliculas() sobre catálogos sintéticos de n
películas que repiten cíclicamente las 9 reglas del catálogo real.
Se ejecuta desde la raíz del repositorio:

    pip install matplotlib
    python experimentos_seccion6.py

Imprime el entorno, la Tabla 5 y la pendiente log-log, y guarda la
Figura 1 en docs/final/grafica_rendimiento_v3.png.
"""
import math
import os
import platform
import statistics
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import src.recomendador as recomendador
from src.peliculas import CATALOGO

TAMANOS = [10**2, 10**3, 10**4, 10**5, 10**6]
ENTRADA = (True, False, False, True)  # (a, c, t, m)
SALIDA = os.path.join("docs", "final", "grafica_rendimiento_v3.png")


def catalogo_sintetico(n):
    reglas = list(CATALOGO.values())
    return {f"pelicula_{i}": reglas[i % len(reglas)] for i in range(n)}


def medir(n):
    """Mediana de 7 ejecuciones (3 para n = 10^6). Devuelve (segundos, recomendadas)."""
    recomendador.CATALOGO = catalogo_sintetico(n)
    repeticiones = 3 if n >= 10**6 else 7
    tiempos = []
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        resultado = recomendador.recomendar_peliculas(*ENTRADA)
        tiempos.append(time.perf_counter() - t0)
    return statistics.median(tiempos), len(resultado)


def pendiente_loglog(xs, ys):
    lx = [math.log10(x) for x in xs]
    ly = [math.log10(y) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def main():
    print(f"Python {platform.python_version()} en {platform.system()} {platform.machine()}")
    filas = []
    for n in TAMANOS:
        seg, k = medir(n)
        filas.append((n, seg, k))
    recomendador.CATALOGO = CATALOGO  # restaurar el catálogo real

    print("\nTabla 5. Tiempo de ejecución según el tamaño del catálogo")
    print(f"{'n':>10} {'Tiempo (ms)':>13} {'ns por película':>17} {'Recomendadas':>14}")
    for n, seg, k in filas:
        print(f"{n:>10,} {seg * 1e3:>13.3f} {seg / n * 1e9:>17.1f} {k:>14,}")

    ns = [f[0] for f in filas]
    ts = [f[1] for f in filas]
    pend = pendiente_loglog(ns, ts)
    por_pelicula = [t / n * 1e9 for n, t in zip(ns, ts)]
    print(f"\nPendiente log-log: {pend:.3f}")
    print(f"Tiempo por película: mínimo {min(por_pelicula):.1f} ns, máximo {max(por_pelicula):.1f} ns")

    # Figura 1: el eje Y del panel derecho se ajusta para mostrar todos los puntos
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    ax1.loglog(ns, ts, "o-", label="Medido")
    ax1.loglog(ns, [ts[0] * n / ns[0] for n in ns], "--", label="Referencia O(n)")
    ax1.set_title(f"Tiempo vs. n (pendiente log-log = {pend:.2f})")
    ax1.set_xlabel("Tamaño del catálogo n (películas)")
    ax1.set_ylabel("Tiempo de recomendar() (s)")
    ax1.legend()
    ax1.grid(True, which="both", alpha=0.3)

    ax2.semilogx(ns, por_pelicula, "s-")
    ax2.set_ylim(0, max(por_pelicula) * 1.2)
    ax2.set_title("t(n)/n: estabilización → O(n)")
    ax2.set_xlabel("Tamaño del catálogo n")
    ax2.set_ylabel("Tiempo por película (ns)")
    ax2.grid(True, which="both", alpha=0.3)

    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    fig.tight_layout()
    fig.savefig(SALIDA, dpi=160)
    print(f"\nFigura guardada en {SALIDA}")


if __name__ == "__main__":
    main()
