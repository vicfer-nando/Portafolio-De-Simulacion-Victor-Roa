"""Generador congruencial lineal explícito, sin fuentes aleatorias externas."""

A = 1664525
C = 1013904223
M = 1 << 32
MAX_N = 1_000_000


def validar_n(n):
    """Limita el tamaño de los experimentos para controlar memoria y tiempo."""
    if type(n) is not int or not 1 <= n <= MAX_N:
        raise ValueError(f"La cantidad debe ser un entero entre 1 y {MAX_N}")


class GeneradorLCG:
    """X0 es el estado inicial: la primera llamada produce X1."""

    def __init__(self, semilla=12345, a=A, c=C, m=M):
        if any(type(v) is not int for v in (a, c, m, semilla)):
            raise ValueError("Los parámetros deben ser enteros")
        if not 2 <= m <= M or not 0 <= a < m or not 0 <= c < m:
            raise ValueError("Se exige 2 <= m <= 2^32 y 0 <= a,c < m")
        if not 0 <= semilla < m:
            raise ValueError("La semilla debe cumplir 0 <= semilla < m")
        if a * (m - 1) + c > (1 << 63) - 1:
            raise ValueError("La configuración excede el long con signo de Java")
        self.a, self.c, self.m = a, c, m
        self.semilla = semilla
        self.reiniciar()

    def reiniciar(self):
        """Restaura X0 para reproducir el experimento."""
        self.estado = self.semilla

    def siguiente_entero(self):
        self.estado = (self.a * self.estado + self.c) % self.m
        return self.estado

    def siguiente_normalizado(self):
        """Avanza un estado y devuelve X/m usando división real."""
        return self.siguiente_entero() / self.m

    def generar(self, n):
        validar_n(n)
        return [self.siguiente_entero() for _ in range(n)]
