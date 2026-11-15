"""LCG de 32 bits compartido con Java; no usa el generador de random."""

A = 1664525
C = 1013904223
M = 4294967296
SEMILLA_PREDETERMINADA = 42


def validar_semilla(semilla: int) -> None:
    if type(semilla) is not int or not 0 <= semilla < M:
        raise ValueError(f"La semilla debe ser un entero entre 0 y {M - 1}.")


class Generador:
    def __init__(self, semilla: int = SEMILLA_PREDETERMINADA):
        validar_semilla(semilla)
        self.estado = semilla

    def siguiente_estado(self) -> int:
        self.estado = (A * self.estado + C) % M
        return self.estado

    def uniforme(self) -> float:
        return self.siguiente_estado() / M


def primeros_valores(semilla: int, cantidad: int = 20) -> list[dict]:
    generador = Generador(semilla)
    filas = []
    for indice in range(1, cantidad + 1):
        estado = generador.siguiente_estado()
        filas.append(dict(indice=indice, semilla=semilla, a=A, c=C, m=M,
                          estado=estado, uniforme=estado / M))
    return filas
