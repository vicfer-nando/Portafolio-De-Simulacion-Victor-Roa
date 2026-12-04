"""Valores conocidos y casos de muestra vacía o unitaria, sin umbrales de p."""

import unittest

import numpy as np
from scipy.stats import kstest

from simulacion.distribuciones import PRINCIPAL, COMPLEMENTARIA
from simulacion.estadisticas import medir_muestra


class TestEstadisticas(unittest.TestCase):
    def test_momentos_y_errores_conocidos(self):
        r = medir_muestra([0, 0.5, 1], PRINCIPAL)
        self.assertAlmostEqual(r["Media experimental"], 0.5)
        self.assertAlmostEqual(r["Varianza experimental (ddof=0)"], 1/6)
        self.assertAlmostEqual(r["Error media (%)"], 25)
        self.assertAlmostEqual(r["Error varianza (%)"], 200)
        self.assertEqual(r["Valores aceptados"], 3)

    def test_ks_distancia_conocida(self):
        r = medir_muestra([0.5], PRINCIPAL)
        # F(0.5)=0.25; el salto empírico en 0.5 pasa de 0 a 1.
        self.assertAlmostEqual(r["KS D"], 0.75)
        self.assertTrue(0 <= r["KS valor p"] <= 1)

    def test_ks_usa_la_acumulada_del_objetivo(self):
        muestra = [0.2, 0.4, 0.7, 0.9]
        for objetivo in (PRINCIPAL, COMPLEMENTARIA):
            with self.subTest(objetivo=objetivo):
                r = medir_muestra(muestra, objetivo)
                esperado = kstest(muestra, objetivo.acumulada)
                self.assertEqual(r["KS D"], esperado.statistic)
                self.assertEqual(r["KS valor p"], esperado.pvalue)

    def test_muestra_vacia(self):
        with np.errstate(all="raise"):
            r = medir_muestra([], PRINCIPAL)
        for campo in ("Media experimental", "Varianza experimental (ddof=0)", "KS D", "KS valor p", "Error media (%)"):
            with self.subTest(campo=campo):
                self.assertTrue(np.isnan(r[campo]))
        self.assertEqual(r["Valores aceptados"], 0)

    def test_muestra_unitaria(self):
        r = medir_muestra([0.7], COMPLEMENTARIA)
        self.assertEqual(r["Varianza experimental (ddof=0)"], 0)
        self.assertAlmostEqual(r["Media experimental"], 0.7)
        self.assertIn("limitada", r["Observación"])

    def test_muestras_invalidas(self):
        for muestra in ([np.nan], [np.inf], [-0.1], [1.1], [[0.5]]):
            with self.subTest(muestra=muestra), self.assertRaises(ValueError):
                medir_muestra(muestra, PRINCIPAL)


if __name__ == "__main__":
    unittest.main()
