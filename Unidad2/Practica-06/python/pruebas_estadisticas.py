"""Estadísticos explícitos y valores p de SciPy para U(0, 1)."""

import numpy as np
from scipy.stats import chi2, kstwo

ALPHA = 0.05
INTERVALOS = 10


def validar_datos(datos):
    valores = np.asarray(datos, dtype=float)
    if valores.ndim != 1 or valores.size == 0:
        raise ValueError("Se requiere una muestra unidimensional no vacía")
    if not np.all(np.isfinite(valores)) or np.any((valores < 0) | (valores >= 1)):
        raise ValueError("Todos los valores deben ser finitos y pertenecer a [0, 1)")
    return valores


def decision(p):
    return "no se rechaza H0" if p >= ALPHA else "se rechaza H0"


def interpretacion(p):
    if p >= ALPHA:
        return "No hay evidencia suficiente contra la uniformidad al 5%; no demuestra H0."
    return "Hay evidencia contra la uniformidad al 5%, bajo los supuestos de la prueba."


def chi_cuadrado(datos):
    valores = validar_datos(datos)
    if valores.size / INTERVALOS < 5:
        raise ValueError("Chi-cuadrado requiere N >= 50 para frecuencias esperadas >= 5")
    observadas = [0] * INTERVALOS
    for valor in valores:
        observadas[min(int(valor * INTERVALOS), INTERVALOS - 1)] += 1
    esperada = len(valores) / INTERVALOS
    estadistico = sum((oi - esperada) ** 2 / esperada for oi in observadas)
    p = float(chi2.sf(estadistico, INTERVALOS - 1))
    return {"chi2": estadistico, "gl": INTERVALOS - 1, "p_chi": p,
            "decision_chi": decision(p), "interpretacion_chi": interpretacion(p)}, observadas


def kolmogorov_smirnov(datos):
    ordenados = np.sort(validar_datos(datos))
    n = len(ordenados)
    # Ambos lados de cada salto de Fn: i/n y (i-1)/n, con i desde 1.
    d_mas = max((i + 1) / n - valor for i, valor in enumerate(ordenados))
    d_menos = max(valor - i / n for i, valor in enumerate(ordenados))
    d = max(d_mas, d_menos)
    p = float(kstwo.sf(d, n))
    return {"d_mas": float(d_mas), "d_menos": float(d_menos), "ks": float(d),
            "p_ks": p, "decision_ks": decision(p), "interpretacion_ks": interpretacion(p)}
