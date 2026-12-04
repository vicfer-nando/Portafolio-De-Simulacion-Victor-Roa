"""Cálculos exactos pequeños y proximidad estadística con tolerancias explícitas."""

import unittest

import numpy as np

from simulacion.distribuciones import generar_uniformes, transformar_exponencial
from simulacion.estadisticas import (
    calcular_momentos, comparar_exponenciales, comparar_uniforme, error_porcentual,
)


class TestEstadisticas(unittest.TestCase):
    def test_momentos_poblacionales(self):
        media, varianza = calcular_momentos(np.array([1.0, 2.0, 3.0, 4.0]))
        self.assertEqual(media, 2.5)
        self.assertEqual(varianza, 1.25)
        self.assertEqual(calcular_momentos([7.0]), (7.0, 0.0))

    def test_error_porcentual(self):
        self.assertAlmostEqual(error_porcentual(2.2, 2.0), 10.0)
        self.assertAlmostEqual(error_porcentual(1.8, 2.0), 10.0)
        self.assertEqual(error_porcentual(4.0, 4.0), 0.0)
        self.assertAlmostEqual(error_porcentual(-1.8, -2.0), 10.0)

    def test_error_porcentual_invalido(self):
        for experimental, teorico in ((1, 0), (np.nan, 1), (1, np.inf), (np.inf, 1)):
            with self.subTest(valores=(experimental, teorico)), self.assertRaises(ValueError):
                error_porcentual(experimental, teorico)

    def test_muestras_invalidas(self):
        for muestra in ([], [[1, 2]], [np.nan], [np.inf], [1j]):
            with self.subTest(muestra=muestra), self.assertRaises(ValueError):
                calcular_momentos(muestra)

    def test_tabla_uniforme(self):
        tabla = comparar_uniforme([0.25, 0.75])
        np.testing.assert_allclose(tabla["Valor teórico"], [0.5, 1 / 12])
        np.testing.assert_allclose(tabla["Valor experimental"], [0.5, 0.0625])
        np.testing.assert_allclose(tabla["Error porcentual (%)"], [0.0, 25.0])

    def test_tabla_exponencial_y_valores_teoricos(self):
        tabla = comparar_exponenciales({0.5: [1, 3], 1.0: [0.5, 1.5], 2.0: [0.25, 0.75]})
        self.assertEqual(tabla.shape, (3, 7))
        np.testing.assert_allclose(tabla["Media teórica"], [2, 1, 0.5])
        np.testing.assert_allclose(tabla["Varianza teórica"], [4, 1, 0.25])
        np.testing.assert_allclose(tabla["Media experimental"], [2, 1, 0.5])
        np.testing.assert_allclose(tabla["Varianza experimental"], [1, 0.25, 0.0625])
        np.testing.assert_allclose(tabla["Error porcentual de la media (%)"], [0, 0, 0])
        np.testing.assert_allclose(tabla["Error porcentual de la varianza (%)"], [75, 75, 75])

    def test_tabla_vacia_invalida(self):
        with self.assertRaises(ValueError):
            comparar_exponenciales({})

    def test_uniforme_proxima_a_teoria(self):
        n = 10_000
        media, varianza = calcular_momentos(generar_uniformes(n, 42))
        # Cinco errores estándar asintóticos: Var(U)=1/12 y mu4=1/80.
        self.assertLess(abs(media - 0.5), 5 * np.sqrt((1 / 12) / n))
        self.assertLess(abs(varianza - 1 / 12), 5 * np.sqrt((1 / 80 - 1 / 144) / n))

    def test_exponencial_proxima_a_teoria(self):
        n = 10_000
        uniformes = generar_uniformes(n, 42)
        for tasa in (0.5, 1.0, 2.0):
            with self.subTest(tasa=tasa):
                media, varianza = calcular_momentos(transformar_exponencial(uniformes, tasa))
                # EE(media)=1/(lambda*sqrt(N)); mu4=9/lambda^4.
                self.assertLess(abs(media - 1 / tasa), 5 / (tasa * np.sqrt(n)))
                self.assertLess(abs(varianza - 1 / tasa**2), 5 * np.sqrt(8 / n) / tasa**2)

    def test_errores_relativos_iguales_por_cambio_de_escala(self):
        u = generar_uniformes()
        tabla = comparar_exponenciales({tasa: transformar_exponencial(u, tasa)
                                       for tasa in (0.5, 1.0, 2.0)})
        for columna in ("Error porcentual de la media (%)", "Error porcentual de la varianza (%)"):
            np.testing.assert_allclose(tabla[columna], tabla[columna].iloc[0], atol=1e-12)


if __name__ == "__main__":
    unittest.main()
