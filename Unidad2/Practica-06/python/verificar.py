"""Casos conocidos, fronteras y referencias independientes de SciPy."""

import math
import sys
import unittest

import numpy as np
from scipy.stats import chisquare, kstest

from benchmark import estimar_pi
from lcg import DEFICIENTE, Parametros, generar
from pruebas_estadisticas import chi_cuadrado, decision, kolmogorov_smirnov


class Verificacion(unittest.TestCase):
    def test_estados_conocidos(self):
        estados, valores = generar(Parametros(), 5)
        self.assertEqual(estados, [1083814273, 378494188, 2479403867, 955863294, 1613448261])
        self.assertEqual(valores, [x / 4294967296 for x in estados])

    def test_periodo_ocho_y_cero(self):
        self.assertEqual(generar(Parametros(1, 5, 1, 8), 8)[0], [6, 7, 4, 5, 2, 3, 0, 1])
        self.assertEqual(generar(Parametros(0, 0, 0, 2), 1), ([0], [0.0]))
        self.assertEqual(generar(DEFICIENTE, 3)[0], [1, 1, 1])

    def test_parametros_invalidos_y_overflow(self):
        for argumentos in ((-1, 5, 1, 8), (0, 1, 0, 1), (0, 8, 1, 8),
                           (0, 1, -1, 8), (0, 2**32 - 1, 1, 2**32),
                           (0, 0, 0, 2**53 + 1)):
            with self.subTest(argumentos=argumentos), self.assertRaises(ValueError):
                Parametros(*argumentos)
        self.assertLess(Parametros().a * (Parametros().m - 1) + Parametros().c, 2**63)
        self.assertEqual(generar(Parametros(0, 1, 0, 2**53), 1)[0], [0])

    def test_cantidades_invalidas(self):
        for n in (0, -1, 1.5):
            with self.assertRaises(ValueError):
                generar(Parametros(), n)
            with self.assertRaises(ValueError):
                estimar_pi(Parametros(), n)

    def test_ks_saltos_y_empates(self):
        ks = kolmogorov_smirnov([0.2, 0.2, 0.8, 0.8])
        self.assertAlmostEqual(ks["d_mas"], 0.3)
        self.assertAlmostEqual(ks["d_menos"], 0.3)
        self.assertAlmostEqual(ks["p_ks"], kstest([0.2, 0.2, 0.8, 0.8], "uniform").pvalue)

    def test_ks_un_dato(self):
        self.assertEqual(kolmogorov_smirnov([0.0])["ks"], 1.0)
        self.assertEqual(kolmogorov_smirnov([0.0])["p_ks"], 0.0)
        self.assertEqual(kolmogorov_smirnov([0.5])["p_ks"], 1.0)

    def test_frecuencias_y_fronteras(self):
        valores = [i / 10 for i in range(10)] * 5
        chi, observadas = chi_cuadrado(valores)
        self.assertEqual(observadas, [5] * 10)
        self.assertEqual(chi["chi2"], 0.0)
        self.assertEqual(chi["p_chi"], 1.0)
        _, ultimas = chi_cuadrado([math.nextafter(1, 0)] * 50)
        self.assertEqual(ultimas[-1], 50)

    def test_referencia_scipy(self):
        _, valores = generar(Parametros(), 10000)
        chi, observadas = chi_cuadrado(valores)
        referencia = chisquare(observadas)
        self.assertAlmostEqual(chi["chi2"], referencia.statistic, places=12)
        self.assertAlmostEqual(chi["p_chi"], referencia.pvalue, places=12)
        ks = kolmogorov_smirnov(valores)
        referencia = kstest(valores, "uniform", method="exact")
        self.assertAlmostEqual(ks["ks"], referencia.statistic, places=14)
        self.assertAlmostEqual(ks["p_ks"], referencia.pvalue, places=12)

    def test_muestras_invalidas(self):
        for datos in ([], [-0.1], [1.0], [math.nan], [math.inf], [[0.1]]):
            with self.assertRaises(ValueError):
                kolmogorov_smirnov(datos)
            with self.assertRaises(ValueError):
                chi_cuadrado(datos)
        with self.assertRaises(ValueError):
            chi_cuadrado([0.5] * 49)

    def test_monte_carlo_independiente(self):
        config = Parametros()
        _, valores = generar(config, 2000)
        referencia = sum(x * x + y * y <= 1 for x, y in zip(valores[::2], valores[1::2]))
        dentro, pi = estimar_pi(config, 1000)
        self.assertEqual(dentro, referencia)
        self.assertEqual(pi, 4 * referencia / 1000)

    def test_umbral_decision(self):
        self.assertEqual(decision(0.05), "no se rechaza H0")
        self.assertEqual(decision(np.nextafter(0.05, 0)), "se rechaza H0")


if __name__ == "__main__":
    resultado = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(Verificacion))
    sys.exit(0 if resultado.wasSuccessful() else 1)
