"""Momentos poblacionales, errores porcentuales y tablas de comparación."""

import numpy as np
import pandas as pd

from .distribuciones import validar_tasa


def calcular_momentos(muestra: np.ndarray) -> tuple[float, float]:
    """Calcula media y varianza con divisor N (ddof=0).

    Se describe la dispersión del conjunto simulado completo; no se aplica
    la corrección N-1 del estimador insesgado de una varianza desconocida.
    """
    if np.iscomplexobj(muestra):
        raise ValueError("La muestra debe contener números reales.")
    datos = np.asarray(muestra, dtype=np.float64)
    if datos.ndim != 1 or datos.size == 0 or not np.all(np.isfinite(datos)):
        raise ValueError("La muestra debe ser un vector no vacío de valores finitos.")
    with np.errstate(over="ignore", invalid="ignore"):
        media = float(np.mean(datos))
        varianza = float(np.var(datos, ddof=0))
    if not np.isfinite(media) or not np.isfinite(varianza):
        raise ValueError("Los momentos no son representables con valores finitos.")
    return media, varianza


def error_porcentual(experimental: float, teorico: float) -> float:
    """Devuelve |experimental - teorico| / |teorico| * 100."""
    if not np.isfinite(experimental) or not np.isfinite(teorico) or teorico == 0:
        raise ValueError("Se requieren valores finitos y un valor teórico no nulo.")
    return float(abs(experimental - teorico) / abs(teorico) * 100)


def comparar_uniforme(uniformes: np.ndarray) -> pd.DataFrame:
    """Compara los momentos observados con E[U]=1/2 y Var(U)=1/12."""
    media, varianza = calcular_momentos(uniformes)
    teoricos = (0.5, 1 / 12)
    experimentales = (media, varianza)
    return pd.DataFrame({
        "Medida": ["Media", "Varianza"],
        "Valor teórico": teoricos,
        "Valor experimental": experimentales,
        "Error porcentual (%)": [
            error_porcentual(exp, teo)
            for exp, teo in zip(experimentales, teoricos)
        ],
    })


def comparar_exponenciales(muestras: dict[float, np.ndarray]) -> pd.DataFrame:
    """Crea una fila por tasa con momentos y errores calculados al ejecutar."""
    if not muestras:
        raise ValueError("Debe proporcionarse al menos una muestra exponencial.")
    filas = []
    for tasa, muestra in muestras.items():
        tasa = validar_tasa(tasa)
        media, varianza = calcular_momentos(muestra)
        media_teorica = 1 / tasa
        varianza_teorica = media_teorica * media_teorica
        if not np.isfinite(varianza_teorica) or varianza_teorica == 0:
            raise ValueError("Los momentos teóricos no son representables con esta tasa.")
        filas.append({
            "Lambda": tasa,
            "Media teórica": media_teorica,
            "Media experimental": media,
            "Varianza teórica": varianza_teorica,
            "Varianza experimental": varianza,
            "Error porcentual de la media (%)": error_porcentual(media, media_teorica),
            "Error porcentual de la varianza (%)": error_porcentual(varianza, varianza_teorica),
        })
    return pd.DataFrame(filas)
