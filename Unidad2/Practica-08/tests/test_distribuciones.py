"""Verificaciones matemáticas, de dominio y de reproducibilidad."""

import unittest
from unittest.mock import patch

import numpy as np

from simulacion.distribuciones import generar_uniformes, transformar_exponencial


class TestUniformes(unittest.TestCase):
    def test_tamano_predeterminado_e_intervalo_abierto(self):
        uniformes = generar_uniformes()
        self.assertEqual(uniformes.shape, (10_000,))
        self.assertTrue(np.all(np.isfinite(uniformes)))
        self.assertTrue(np.all((uniformes > 0) & (uniformes < 1)))

    def test_semilla_reproducible(self):
        np.testing.assert_array_equal(generar_uniformes(100, 73), generar_uniformes(100, 73))
        self.assertFalse(np.array_equal(generar_uniformes(100, 73), generar_uniformes(100, 74)))

    def test_generador_local_no_altera_estado_global(self):
        estado = np.random.get_state()
        generar_uniformes()
        nuevo_estado = np.random.get_state()
        np.testing.assert_array_equal(estado[1], nuevo_estado[1])
        self.assertEqual(estado[2:], nuevo_estado[2:])

    def test_repite_solo_las_posiciones_con_cero(self):
        with patch("simulacion.distribuciones.np.random.Generator") as constructor:
            constructor.return_value.random.side_effect = [
                np.array([0.0, 0.25, 0.75]), np.array([0.5]),
            ]
            np.testing.assert_array_equal(generar_uniformes(3), [0.5, 0.25, 0.75])
            self.assertEqual(constructor.return_value.random.call_count, 2)

    def test_tamanos_invalidos(self):
        for n in (0, -1, 2.5, True):
            with self.subTest(n=n), self.assertRaises(ValueError):
                generar_uniformes(n)

    def test_semillas_invalidas(self):
        for semilla in (-1, 1.5, True):
            with self.subTest(semilla=semilla), self.assertRaises(ValueError):
                generar_uniformes(10, semilla)


class TestTransformadaInversa(unittest.TestCase):
    def test_formula_con_valores_conocidos(self):
        # F(x)=1-exp(-lambda*x) permite construir pares con solución conocida.
        uniformes = np.array([0.5, 0.75, 0.875])
        esperados = np.array([np.log(2), np.log(4), np.log(8)]) / 0.5
        np.testing.assert_allclose(transformar_exponencial(uniformes, 0.5), esperados,
                                   rtol=1e-14)

    def test_recuperacion_mediante_acumulada(self):
        uniformes = generar_uniformes()
        for tasa in (0.5, 1.0, 2.0):
            muestra = transformar_exponencial(uniformes, tasa)
            recuperados = -np.expm1(-tasa * muestra)
            np.testing.assert_allclose(recuperados, uniformes, rtol=1e-14, atol=1e-15)

    def test_finitud_tamano_y_no_negatividad(self):
        uniformes = generar_uniformes()
        for tasa in (0.5, 1.0, 2.0):
            muestra = transformar_exponencial(uniformes, tasa)
            self.assertEqual(muestra.size, 10_000)
            self.assertTrue(np.all(np.isfinite(muestra)))
            self.assertTrue(np.all(muestra >= 0))

    def test_extremos_del_intervalo_abierto(self):
        uniformes = np.array([np.nextafter(0.0, 1.0), np.nextafter(1.0, 0.0)])
        muestra = transformar_exponencial(uniformes, 0.5)
        self.assertTrue(np.all(np.isfinite(muestra)))
        self.assertTrue(np.all(muestra > 0))

    def test_tasas_invalidas(self):
        for tasa in (0, -0.5, np.inf, -np.inf, np.nan, True, "0.5", 1j):
            with self.subTest(tasa=tasa), self.assertRaises(ValueError):
                transformar_exponencial(np.array([0.5]), tasa)

    def test_uniformes_invalidos(self):
        for uniformes in ([], [[0.5]], [0.0], [1.0], [-0.1], [1.1], [np.nan], [np.inf], [1j]):
            with self.subTest(uniformes=uniformes), self.assertRaises(ValueError):
                transformar_exponencial(uniformes, 0.5)

    def test_muestra_original_se_conserva_y_se_comparte(self):
        uniformes = generar_uniformes()
        copia = uniformes.copy()
        base = transformar_exponencial(uniformes, 1.0)
        for tasa in (0.5, 1.0, 2.0):
            np.testing.assert_allclose(transformar_exponencial(uniformes, tasa), base / tasa)
        np.testing.assert_array_equal(uniformes, copia)

    def test_rechaza_resultados_no_representables(self):
        with self.assertRaises(ValueError):
            transformar_exponencial([0.99], np.nextafter(0.0, 1.0))


if __name__ == "__main__":
    unittest.main()
