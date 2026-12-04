"""Núcleo vectorizado del método de Von Neumann con N fijo de candidatos."""

from dataclasses import dataclass
from numbers import Integral, Real
from typing import Callable

import numpy as np
from numpy.typing import ArrayLike, NDArray

from .distribuciones import Objetivo, Propuesta, constante_minima


def validar_n(n: int) -> int:
    """Rechaza enteros no positivos, booleanos y conversiones implícitas."""
    if isinstance(n, bool) or not isinstance(n, Integral) or n <= 0:
        raise ValueError("N debe ser un entero positivo de candidatos.")
    return int(n)


def validar_m(m: float) -> float:
    """Con densidades normalizadas, una envolvente válida exige M >= 1."""
    if isinstance(m, bool) or not isinstance(m, Real) or not np.isfinite(m) or m < 1:
        raise ValueError("M debe ser un número real finito mayor o igual a 1.")
    return float(m)


def evaluar_candidatos(
    x: ArrayLike,
    u: ArrayLike,
    f: Callable,
    g: Callable,
    m: float,
) -> tuple[NDArray[np.float64], NDArray[np.bool_]]:
    """Calcula R=f(X)/(M*g(X)) y decide U<=R sin recortar probabilidades.

    Esta función permite comprobar el criterio con pares (X,U) conocidos.
    La comprobación global de la envolvente de los modelos implementados
    se realiza además en simular, antes de consumir números aleatorios.
    """
    m = validar_m(m)
    x = np.asarray(x, dtype=float)
    u = np.asarray(u, dtype=float)
    if x.ndim != 1 or x.size == 0 or x.shape != u.shape:
        raise ValueError("X y U deben ser vectores no vacíos de igual tamaño.")
    for nombre, valores in (("X", x), ("U", u)):
        if np.any(~np.isfinite(valores)) or np.any((valores < 0) | (valores > 1)):
            raise ValueError(f"{nombre} debe contener valores finitos en [0, 1].")
    fx = np.asarray(f(x), dtype=float)
    gx = np.asarray(g(x), dtype=float)
    if fx.shape != x.shape or gx.shape != x.shape:
        raise ValueError("Las densidades deben devolver un valor por candidato.")
    if np.any(~np.isfinite(fx)) or np.any(fx < 0):
        raise ValueError("La densidad objetivo debe ser finita y no negativa.")
    if np.any(~np.isfinite(gx)) or np.any(gx <= 0):
        raise ValueError("La propuesta debe tener densidad finita positiva en cada candidato.")

    # La fórmula general se conserva también para los casos R=X y R=X².
    razon = fx / (m * gx)
    if np.any(~np.isfinite(razon)) or np.any((razon < 0) | (razon > 1)):
        raise ValueError("Envolvente inválida: f(X) excede M*g(X). No se recorta R.")
    aceptado = u <= razon
    return razon, aceptado


@dataclass(frozen=True)
class Resultado:
    """Conserva todos los pares, razones y decisiones de una simulación."""

    identificador: str
    objetivo: Objetivo
    propuesta: Propuesta
    m: float
    x: NDArray[np.float64]
    u: NDArray[np.float64]
    razon: NDArray[np.float64]
    aceptado: NDArray[np.bool_]

    @property
    def n(self) -> int:
        return self.x.size

    @property
    def n_aceptados(self) -> int:
        return int(np.count_nonzero(self.aceptado))

    @property
    def n_rechazados(self) -> int:
        return int(np.count_nonzero(~self.aceptado))

    @property
    def aceptados(self) -> NDArray[np.float64]:
        return self.x[self.aceptado]

    @property
    def rechazados(self) -> NDArray[np.float64]:
        return self.x[~self.aceptado]

    @property
    def u_aceptados(self) -> NDArray[np.float64]:
        return self.u[self.aceptado]

    @property
    def u_rechazados(self) -> NDArray[np.float64]:
        return self.u[~self.aceptado]

    @property
    def eficiencia(self) -> float:
        return (self.n_aceptados / self.n) * 100

    @property
    def eficiencia_teorica(self) -> float:
        return (1 / self.m) * 100


def simular(
    n: int,
    objetivo: Objetivo,
    propuesta: Propuesta,
    m: float,
    rng_x: np.random.Generator,
    rng_u: np.random.Generator,
    identificador: str = "experimento",
) -> Resultado:
    """Evalúa exactamente N candidatos; los rechazos no se reemplazan.

    Los flujos separados de X y U proceden de SeedSequence.spawn.
    La máscara vectorial equivale a ejecutar N decisiones en un bucle.
    """
    n = validar_n(n)
    m = validar_m(m)
    minimo = constante_minima(objetivo, propuesta)
    if m < minimo:
        raise ValueError(f"Envolvente inválida en el soporte: se necesita M >= {minimo}.")
    if rng_x is rng_u:
        raise ValueError("Utilice flujos separados para los candidatos y U.")

    x = propuesta.generar(rng_x, n)
    u = rng_u.random(n)
    razon, aceptado = evaluar_candidatos(x, u, objetivo.densidad, propuesta.densidad, m)
    resultado = Resultado(identificador, objetivo, propuesta, m, x, u, razon, aceptado)
    if resultado.n_aceptados + resultado.n_rechazados != n:
        raise RuntimeError("Los contadores no forman una partición de N.")
    return resultado
