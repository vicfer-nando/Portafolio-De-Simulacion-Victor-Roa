"""Monte Carlo independiente de las pruebas de uniformidad."""

import math
from statistics import median
from time import perf_counter

from lcg import validar_cantidad

TAMANOS = (1000, 10000, 100000, 1000000)
REPETICIONES = 5
CALENTAMIENTOS = 3


def estimar_pi(parametros, n):
    validar_cantidad(n)
    estado = parametros.semilla
    dentro = 0
    # Cada punto consume dos estados consecutivos; cada N reinicia la semilla.
    for _ in range(n):
        estado = (parametros.a * estado + parametros.c) % parametros.m
        x = estado / parametros.m
        estado = (parametros.a * estado + parametros.c) % parametros.m
        y = estado / parametros.m
        if x * x + y * y <= 1.0:
            dentro += 1
    return dentro, 4.0 * dentro / n


def medir(parametros):
    for _ in range(CALENTAMIENTOS):
        estimar_pi(parametros, max(TAMANOS))
    resumen, mediciones = [], []
    for n in TAMANOS:
        tiempos = []
        for repeticion in range(1, REPETICIONES + 1):
            inicio = perf_counter()
            dentro, pi = estimar_pi(parametros, n)
            segundos = perf_counter() - inicio
            tiempos.append(segundos)
            mediciones.append({"n": n, "repeticion": repeticion, "tiempo_s": segundos})
        resumen.append({"n": n, "dentro": dentro, "pi_estimado": pi,
                        "error_absoluto": abs(pi - math.pi), "tiempo_s": median(tiempos),
                        "repeticiones": REPETICIONES, "calentamientos": CALENTAMIENTOS})
    return resumen, mediciones
