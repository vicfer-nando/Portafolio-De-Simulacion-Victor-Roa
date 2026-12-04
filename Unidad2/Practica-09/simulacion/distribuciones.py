"""Densidades normalizadas, acumuladas y generadores de las propuestas."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike, NDArray


@dataclass(frozen=True)
class Objetivo:
    """Familia f(x) = (potencia + 1)*x**potencia sobre [0, 1]."""

    identificador: str
    potencia: int
    formula: str

    def densidad(self, x: ArrayLike) -> NDArray[np.float64]:
        valores = np.asarray(x, dtype=float)
        dentro = (valores >= 0) & (valores <= 1)
        # Evaluar la potencia solo en el soporte evita desbordamientos fuera.
        base = np.where(dentro, valores, 0.0)
        return np.where(dentro, (self.potencia + 1) * base**self.potencia, 0.0)

    def acumulada(self, x: ArrayLike) -> NDArray[np.float64]:
        valores = np.asarray(x, dtype=float)
        return np.clip(valores, 0.0, 1.0) ** (self.potencia + 1)

    @property
    def media(self) -> float:
        return (self.potencia + 1) / (self.potencia + 2)

    @property
    def varianza(self) -> float:
        segundo_momento = (self.potencia + 1) / (self.potencia + 3)
        return segundo_momento - self.media**2


@dataclass(frozen=True)
class Propuesta:
    """Propuesta uniforme o lineal creciente, ambas con soporte [0, 1]."""

    identificador: str
    formula: str

    def __post_init__(self) -> None:
        if self.identificador not in {"uniforme", "alternativa"}:
            raise ValueError("Propuesta desconocida.")

    def densidad(self, x: ArrayLike) -> NDArray[np.float64]:
        valores = np.asarray(x, dtype=float)
        dentro = (valores >= 0) & (valores <= 1)
        interior = np.ones_like(valores) if self.identificador == "uniforme" else 0.5 + valores
        return np.where(dentro, interior, 0.0)

    def transformar_uniformes(self, v: ArrayLike) -> NDArray[np.float64]:
        """Transforma V en candidatos; nunca genera la distribución objetivo."""
        valores = np.asarray(v, dtype=float)
        if np.any(~np.isfinite(valores)) or np.any((valores < 0) | (valores > 1)):
            raise ValueError("V debe pertenecer a [0, 1].")
        if self.identificador == "uniforme":
            return valores.copy()
        return (np.sqrt(1 + 8 * valores) - 1) / 2

    def generar(self, rng: np.random.Generator, n: int) -> NDArray[np.float64]:
        """Consume exactamente n uniformes V del flujo de candidatos."""
        return self.transformar_uniformes(rng.random(n))


PRINCIPAL = Objetivo("principal", 1, "f(x) = 2x")
COMPLEMENTARIA = Objetivo("complementaria", 2, "f(x) = 3x²")
UNIFORME = Propuesta("uniforme", "g(x) = 1")
ALTERNATIVA = Propuesta("alternativa", "g(x) = 0.5 + x")


def constante_minima(objetivo: Objetivo, propuesta: Propuesta) -> float:
    """Máximo analítico de f/g, válido en todo [0, 1], incluidos extremos.

    Para potencias 1 y 2, f/g es creciente con ambas propuestas.
    Su máximo se alcanza en x=1. No se aproxima mediante una malla.
    """
    if objetivo.potencia not in {1, 2}:
        raise ValueError("Solo se admiten objetivos de potencia 1 o 2.")
    return (objetivo.potencia + 1) / float(propuesta.densidad(1.0))
