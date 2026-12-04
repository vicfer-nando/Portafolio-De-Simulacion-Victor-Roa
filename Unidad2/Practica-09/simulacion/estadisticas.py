"""Momentos experimentales y comprobación complementaria de Kolmogórov-Smirnov."""

import numpy as np
from scipy.stats import kstest

from .aceptacion_rechazo import Resultado
from .distribuciones import Objetivo


def medir_muestra(muestra, objetivo: Objetivo) -> dict:
    """Varianza con ddof=0; para una muestra vacía devuelve NaN, sin avisos.

    Con un único valor la varianza descriptiva es cero y KS está definido,
    aunque la información estadística disponible es muy limitada.
    """
    muestra = np.asarray(muestra, dtype=float)
    if muestra.ndim != 1 or np.any(~np.isfinite(muestra)):
        raise ValueError("La muestra debe ser un vector de valores finitos.")
    if np.any((muestra < 0) | (muestra > 1)):
        raise ValueError("La muestra debe pertenecer al soporte [0, 1].")
    media = float(np.mean(muestra)) if muestra.size else np.nan
    varianza = float(np.var(muestra, ddof=0)) if muestra.size else np.nan
    prueba = kstest(muestra, objetivo.acumulada) if muestra.size else None
    return {
        "Valores aceptados": int(muestra.size),
        "Media experimental": media,
        "Media teórica": objetivo.media,
        "Error media (%)": abs(media - objetivo.media) / abs(objetivo.media) * 100,
        "Varianza experimental (ddof=0)": varianza,
        "Varianza teórica": objetivo.varianza,
        "Error varianza (%)": abs(varianza - objetivo.varianza) / abs(objetivo.varianza) * 100,
        "KS D": float(prueba.statistic) if prueba else np.nan,
        "KS valor p": float(prueba.pvalue) if prueba else np.nan,
        "Observación": (
            "Sin aceptados: indicadores no disponibles" if not muestra.size
            else "Un aceptado: información muy limitada" if muestra.size == 1
            else "Comprobación complementaria"
        ),
    }


def resumir_estadisticas(resultado: Resultado) -> dict:
    """Incluye identidad y tamaño para evitar mezclar experimentos."""
    return {
        "Experimento": resultado.identificador,
        "Distribución objetivo": resultado.objetivo.formula,
        "Distribución propuesta": resultado.propuesta.formula,
        "Número de candidatos": resultado.n,
        **medir_muestra(resultado.aceptados, resultado.objetivo),
    }
