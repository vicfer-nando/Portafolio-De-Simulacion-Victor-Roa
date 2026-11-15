"""Experimento escalar equivalente al de Java, con cronometraje interno."""

from dataclasses import dataclass
import math
import time

from generador import Generador

TAMANOS = (1_000, 10_000, 100_000, 1_000_000)
MAX_N = 2_147_483_647


def validar_n(n: int) -> None:
    if type(n) is not int or not 1 <= n <= MAX_N:
        raise ValueError(f"N debe ser un entero entre 1 y {MAX_N}.")


def estimar_pi(dentro: int, n: int) -> float:
    validar_n(n)
    if type(dentro) is not int or not 0 <= dentro <= n:
        raise ValueError("El número de puntos dentro debe ser un entero entre 0 y N.")
    return 4.0 * (dentro / n)


@dataclass(frozen=True)
class Resultado:
    n: int
    semilla: int
    dentro: int
    fuera: int
    pi_estimado: float
    error_absoluto: float
    tiempo_ms: float


def simular(n: int, semilla: int = 42) -> Resultado:
    validar_n(n)
    # La validación está fuera de la región medida en ambos lenguajes.
    from generador import validar_semilla
    validar_semilla(semilla)
    inicio = time.perf_counter()
    generador = Generador(semilla)
    dentro = 0
    for _ in range(n):
        x = generador.uniforme()
        y = generador.uniforme()
        if x * x + y * y <= 1.0:
            dentro += 1
    pi_estimado = 4.0 * (dentro / n)
    tiempo_ms = (time.perf_counter() - inicio) * 1000.0
    return Resultado(n, semilla, dentro, n - dentro, pi_estimado,
                     abs(math.pi - pi_estimado), tiempo_ms)
