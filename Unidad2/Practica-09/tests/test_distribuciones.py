"""Comprobaciones analíticas de densidades, acumuladas y propuestas."""

import unittest

import numpy as np
from scipy.integrate import quad

from simulacion.distribuciones import (
    PRINCIPAL, COMPLEMENTARIA, UNIFORME, ALTERNATIVA, constante_minima,
)


class TestDistribuciones(unittest.TestCase):
    def test_densidades_dentro_y_fuera_del_soporte(self):
        x = [-2, -0.01, 0, 0.5, 1, 1.01, 2]
        for modelo, esperado in (
            (PRINCIPAL, [0, 0, 0, 1, 2, 0, 0]),
            (COMPLEMENTARIA, [0, 0, 0, 0.75, 3, 0, 0]),
            (UNIFORME, [0, 0, 1, 1, 1, 0, 0]),
            (ALTERNATIVA, [0, 0, 0.5, 1, 1.5, 0, 0]),
        ):
            with self.subTest(modelo=modelo):
                np.testing.assert_allclose(modelo.densidad(x), esperado)

    def test_densidades_normalizadas(self):
        for modelo in (PRINCIPAL, COMPLEMENTARIA, UNIFORME, ALTERNATIVA):
            with self.subTest(modelo=modelo):
                integral, _ = quad(lambda x: float(modelo.densidad(x)), 0, 1)
                self.assertAlmostEqual(integral, 1.0)

    def test_acumuladas_completas_y_monotonas(self):
        for modelo, valor_medio in ((PRINCIPAL, 0.25), (COMPLEMENTARIA, 0.125)):
            with self.subTest(modelo=modelo):
                np.testing.assert_allclose(modelo.acumulada([-np.inf, -1, 0, 0.5, 1, 2, np.inf]),
                                           [0, 0, 0, valor_medio, 1, 1, 1])
                self.assertTrue(np.all(np.diff(modelo.acumulada(np.linspace(-1, 2, 100))) >= 0))

    def test_momentos_analiticos(self):
        self.assertAlmostEqual(PRINCIPAL.media, 2/3)
        self.assertAlmostEqual(PRINCIPAL.varianza, 1/18)
        self.assertAlmostEqual(COMPLEMENTARIA.media, 3/4)
        self.assertAlmostEqual(COMPLEMENTARIA.varianza, 3/80)

    def test_envolventes_y_maximos(self):
        x = np.linspace(0, 1, 10001)
        for objetivo, propuesta, m in (
            (PRINCIPAL, UNIFORME, 2), (COMPLEMENTARIA, UNIFORME, 3),
            (PRINCIPAL, ALTERNATIVA, 4/3),
        ):
            with self.subTest(objetivo=objetivo, propuesta=propuesta):
                self.assertEqual(constante_minima(objetivo, propuesta), m)
                self.assertTrue(np.all(objetivo.densidad(x) <= m * propuesta.densidad(x)))
                self.assertAlmostEqual(float(objetivo.densidad(1) / propuesta.densidad(1)), m)

    def test_inversa_propuesta_alternativa(self):
        v = np.array([0, 0.01, 0.2, 0.5, 0.9, 1])
        x = ALTERNATIVA.transformar_uniformes(v)
        np.testing.assert_allclose((x + x**2) / 2, v, atol=1e-15)
        np.testing.assert_allclose(UNIFORME.transformar_uniformes(v), v)
        self.assertEqual(x[0], 0)
        self.assertEqual(x[-1], 1)

    def test_transformacion_rechaza_uniformes_invalidos(self):
        for v in ([-0.1], [1.1], [np.nan], [np.inf]):
            with self.subTest(v=v), self.assertRaises(ValueError):
                ALTERNATIVA.transformar_uniformes(v)


if __name__ == "__main__":
    unittest.main()
