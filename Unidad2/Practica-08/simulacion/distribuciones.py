"""Generación uniforme y transformación matemática a la distribución exponencial."""

from numbers import Integral, Real

import numpy as np

N_PREDETERMINADO = 10_000
SEMILLA_PREDETERMINADA = 42
TASAS = (0.5, 1.0, 2.0)


def validar_tasa(tasa: float) -> float:
    """Devuelve lambda como float si es un número real, finito y positivo."""
    if isinstance(tasa, (bool, np.bool_)) or not isinstance(tasa, Real):
        raise ValueError("Lambda debe ser un número real, finito y mayor que cero.")
    tasa = float(tasa)
    if not np.isfinite(tasa) or tasa <= 0:
        raise ValueError("Lambda debe ser finito y estrictamente mayor que cero.")
    return tasa


def generar_uniformes(
    n: int = N_PREDETERMINADO,
    semilla: int | None = SEMILLA_PREDETERMINADA,
) -> np.ndarray:
    """Genera n valores en (0, 1) con un generador local PCG64 de NumPy.

    NumPy produce valores en [0, 1). Si aparece un cero, se vuelve a
    muestrear únicamente esa posición para garantizar el intervalo abierto.
    No se desplazan ni recortan los demás valores.
    """
    if isinstance(n, (bool, np.bool_)) or not isinstance(n, Integral) or n <= 0:
        raise ValueError("El tamaño de la muestra debe ser un entero positivo.")
    if semilla is not None and (
        isinstance(semilla, (bool, np.bool_))
        or not isinstance(semilla, Integral)
        or semilla < 0
    ):
        raise ValueError("La semilla debe ser un entero no negativo o None.")
    generador = np.random.Generator(np.random.PCG64(semilla))
    uniformes = generador.random(int(n))
    ceros = uniformes == 0.0
    while np.any(ceros):
        uniformes[ceros] = generador.random(int(np.count_nonzero(ceros)))
        ceros = uniformes == 0.0
    return uniformes


def transformar_exponencial(uniformes: np.ndarray, tasa: float) -> np.ndarray:
    """Aplica X = -ln(1-U)/lambda sin un generador exponencial directo.

    Rechaza muestras vacías, no unidimensionales, no finitas o fuera de (0,1).
    log1p(-u) conserva precisión cuando u está muy próximo a cero.
    """
    tasa = validar_tasa(tasa)
    if np.iscomplexobj(uniformes):
        raise ValueError("Los uniformes deben ser números reales.")
    u = np.asarray(uniformes, dtype=np.float64)
    if u.ndim != 1 or u.size == 0:
        raise ValueError("Se requiere un vector uniforme no vacío.")
    if not np.all(np.isfinite(u)) or np.any((u <= 0) | (u >= 1)):
        raise ValueError("Todos los uniformes deben pertenecer a (0, 1).")
    with np.errstate(over="ignore", under="ignore"):
        exponenciales = -np.log1p(-u) / tasa
    if not np.all(np.isfinite(exponenciales)) or np.any(exponenciales < 0):
        raise ValueError("La transformación no es representable con valores finitos.")
    return exponenciales
