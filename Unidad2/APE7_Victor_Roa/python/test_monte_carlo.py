"""Pruebas de propiedades y casos conocidos, sin dependencias de pruebas externas."""

import math
from pathlib import Path
import sys
import tempfile
import unittest

import pandas as pd

from generador import Generador, M, primeros_valores
from monte_carlo import estimar_pi, simular, validar_n

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comparar_resultados import comparar


class PruebasGenerador(unittest.TestCase):
    def test_estados_conocidos(self):
        g = Generador(42)
        self.assertEqual([g.siguiente_estado() for _ in range(5)],
                         [1083814273, 378494188, 2479403867, 955863294, 1613448261])

    def test_reproducibilidad(self):
        self.assertEqual(primeros_valores(42, 1000), primeros_valores(42, 1000))

    def test_semillas_distintas(self):
        self.assertNotEqual(primeros_valores(0), primeros_valores(1))

    def test_intervalo_y_semillas_extremas(self):
        for semilla in (0, 42, M - 1):
            g = Generador(semilla)
            for _ in range(10000):
                self.assertTrue(0 <= g.uniforme() < 1)

    def test_semilla_invalida(self):
        for semilla in (-1, M, 1.5, True, "42"):
            with self.subTest(semilla=semilla), self.assertRaises(ValueError):
                Generador(semilla)

    def test_normalizacion_exacta(self):
        for fila in primeros_valores(42):
            self.assertEqual(fila["uniforme"], fila["estado"] / M)


class PruebasMonteCarlo(unittest.TestCase):
    def test_formula(self):
        self.assertEqual(estimar_pi(3, 4), 3.0)
        self.assertEqual(estimar_pi(0, 10), 0.0)
        self.assertEqual(estimar_pi(10, 10), 4.0)

    def test_n_invalido(self):
        for n in (0, -1, 0.5, True, "1000", 2**31):
            with self.subTest(n=n), self.assertRaises(ValueError):
                validar_n(n)

    def test_conteo_invalido(self):
        for dentro in (-1, 11, 0.5, True):
            with self.subTest(dentro=dentro), self.assertRaises(ValueError):
                estimar_pi(dentro, 10)

    def test_primer_punto_conocido(self):
        r = simular(1, 42)
        self.assertEqual((r.dentro, r.fuera, r.pi_estimado), (1, 0, 4.0))

    def test_error_y_conteos(self):
        r = simular(10000, 42)
        self.assertEqual(r.dentro + r.fuera, r.n)
        self.assertEqual(r.pi_estimado, 4 * (r.dentro / r.n))
        self.assertEqual(r.error_absoluto, abs(math.pi - r.pi_estimado))
        self.assertGreater(r.tiempo_ms, 0)

    def test_simulacion_reproducible(self):
        a, b = simular(10000, 123), simular(10000, 123)
        self.assertEqual((a.dentro, a.pi_estimado), (b.dentro, b.pi_estimado))

    def test_exportacion_secuencia(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "secuencia.csv"
            filas = primeros_valores(42)
            pd.DataFrame(filas).to_csv(ruta, index=False, float_format="%.17g")
            leido = pd.read_csv(ruta, float_precision="round_trip")
            self.assertEqual(leido.estado.tolist(), [f["estado"] for f in filas])
            self.assertEqual(leido.uniforme.tolist(), [f["uniforme"] for f in filas])

    def test_validacion_rechaza_csv_incompleto(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio)
            pd.DataFrame({"n": [1000]}).to_csv(ruta / "resultados_python.csv", index=False)
            with self.assertRaises(ValueError):
                comparar(ruta)
            self.assertIn("ERROR", (ruta / "validacion_cruzada.txt").read_text(encoding="utf-8"))
            self.assertFalse((ruta / "comparacion_resultados.csv").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2, testRunner=unittest.TextTestRunner(stream=sys.stdout, verbosity=2))
