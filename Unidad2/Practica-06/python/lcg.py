"""LCG reproducible con el mismo dominio entero que la versión Java."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Parametros:
    semilla: int = 42
    a: int = 1664525
    c: int = 1013904223
    m: int = 4294967296

    def __post_init__(self):
        if any(type(v) is not int for v in (self.semilla, self.a, self.c, self.m)):
            raise ValueError("Los parámetros deben ser enteros")
        if not 2 <= self.m <= 2**53:
            raise ValueError("El módulo debe estar entre 2 y 2^53")
        if not all(0 <= v < self.m for v in (self.semilla, self.a, self.c)):
            raise ValueError("Semilla, a y c deben pertenecer a [0, m)")
        if self.a * (self.m - 1) + self.c > 2**63 - 1:
            raise ValueError("a*(m-1)+c excede el long de Java")


DEFICIENTE = Parametros(1, 1, 0, 16)  # Punto fijo: período 1, todos los U son 1/16.


def validar_cantidad(n):
    if type(n) is not int or not 1 <= n <= 2**31 - 1:
        raise ValueError("La cantidad debe ser un entero positivo de 32 bits")


def generar(parametros, n):
    validar_cantidad(n)
    estado = parametros.semilla
    estados = []
    for _ in range(n):
        estado = (parametros.a * estado + parametros.c) % parametros.m
        estados.append(estado)
    return estados, [estado / parametros.m for estado in estados]
