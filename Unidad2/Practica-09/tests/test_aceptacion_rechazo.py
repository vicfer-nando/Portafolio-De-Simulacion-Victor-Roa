"""Criterios deterministas, invariantes y tolerancias binomiales justificadas."""

import unittest

import numpy as np

from simulacion.aceptacion_rechazo import evaluar_candidatos, simular
from simulacion.distribuciones import PRINCIPAL, COMPLEMENTARIA, UNIFORME, ALTERNATIVA


def flujos(semilla=123):
    return tuple(np.random.Generator(np.random.PCG64(h)) for h in np.random.SeedSequence(semilla).spawn(2))


class TestAceptacionRechazo(unittest.TestCase):
    def test_decisiones_principal_incluyen_igualdad(self):
        x = np.array([0, 0.25, 0.5, 0.75, 1])
        u = np.array([0, 0.3, 0.5, 0.2, 1])
        r, aceptado = evaluar_candidatos(x, u, PRINCIPAL.densidad, UNIFORME.densidad, 2)
        np.testing.assert_allclose(r, x)
        np.testing.assert_array_equal(aceptado, [True, False, True, True, True])

    def test_decisiones_complementaria(self):
        x = np.array([0, 0.25, 0.5, 0.75, 1])
        u = [0, 0.07, 0.25, 0.6, 1]
        r, aceptado = evaluar_candidatos(x, u, COMPLEMENTARIA.densidad, UNIFORME.densidad, 3)
        np.testing.assert_allclose(r, x**2)
        np.testing.assert_array_equal(aceptado, [True, False, True, False, True])

    def test_alternativa_usa_razon_general(self):
        x = np.array([0, 0.25, 0.5, 0.75, 1])
        r, aceptado = evaluar_candidatos(x, [0.1, 0.4, 0.75, 0.95, 1],
                                       PRINCIPAL.densidad, ALTERNATIVA.densidad, 4/3)
        np.testing.assert_allclose(r, [0, 0.5, 0.75, 0.9, 1])
        np.testing.assert_array_equal(aceptado, [False, True, True, False, True])

    def test_cantidad_soporte_particion_y_eficiencia(self):
        for objetivo, propuesta, m in (
            (PRINCIPAL, UNIFORME, 2), (COMPLEMENTARIA, UNIFORME, 3),
            (PRINCIPAL, ALTERNATIVA, 4/3),
        ):
            with self.subTest(objetivo=objetivo, propuesta=propuesta):
                r = simular(1000, objetivo, propuesta, m, *flujos())
                for valores in (r.x, r.u, r.razon):
                    self.assertEqual(valores.size, 1000)
                    self.assertTrue(np.all((valores >= 0) & (valores <= 1)))
                self.assertTrue(np.all(r.x < 1))
                self.assertTrue(np.all(r.u < 1))
                np.testing.assert_allclose(r.razon, objetivo.densidad(r.x)/(m*propuesta.densidad(r.x)))
                np.testing.assert_array_equal(r.aceptado, r.u <= r.razon)
                np.testing.assert_array_equal(r.u_aceptados, r.u[r.aceptado])
                np.testing.assert_array_equal(r.u_rechazados, r.u[~r.aceptado])
                np.testing.assert_array_equal(np.sort(np.r_[r.aceptados, r.rechazados]), np.sort(r.x))
                self.assertEqual(r.n_aceptados + r.n_rechazados, 1000)
                self.assertEqual(r.eficiencia, r.n_aceptados/1000*100)
                self.assertAlmostEqual(r.eficiencia_teorica, 100/m)

    def test_reproducibilidad(self):
        a = simular(80, PRINCIPAL, UNIFORME, 2, *flujos(42))
        b = simular(80, PRINCIPAL, UNIFORME, 2, *flujos(42))
        for nombre in ("x", "u", "razon", "aceptado"):
            np.testing.assert_array_equal(getattr(a, nombre), getattr(b, nombre))

    def test_n_invalido(self):
        for n in (0, -1, 1.5, 10.0, True, "10", None):
            with self.subTest(n=n), self.assertRaises(ValueError):
                simular(n, PRINCIPAL, UNIFORME, 2, *flujos())

    def test_m_invalido(self):
        for m in (0, -2, 0.5, np.nan, np.inf, True, "2", None):
            with self.subTest(m=m), self.assertRaises(ValueError):
                simular(5, PRINCIPAL, UNIFORME, m, *flujos())

    def test_envolvente_global_invalida_aunque_no_se_visite_el_maximo(self):
        for objetivo, propuesta, m in (
            (PRINCIPAL, UNIFORME, 1.9999), (COMPLEMENTARIA, UNIFORME, 2.9999),
            (PRINCIPAL, ALTERNATIVA, 1.3333),
        ):
            with self.subTest(m=m), self.assertRaisesRegex(ValueError, "Envolvente inválida"):
                simular(1, objetivo, propuesta, m, *flujos())

    def test_no_recorta_razones_invalidas(self):
        with self.assertRaisesRegex(ValueError, "No se recorta"):
            evaluar_candidatos([1], [0.2], PRINCIPAL.densidad, UNIFORME.densidad, 1)

    def test_mayor_m_valido_reduce_razon(self):
        r = simular(300, PRINCIPAL, UNIFORME, 4, *flujos())
        np.testing.assert_allclose(r.razon, r.x/2)
        self.assertEqual(r.eficiencia_teorica, 25)

    def test_datos_y_densidades_invalidos(self):
        for x, u in (([], []), ([0.2], [0.2, 0.3]), ([[0.2]], [[0.3]]),
                     ([np.nan], [0.2]), ([0.1], [np.inf]), ([1.1], [0.2]), ([0.1], [-0.1])):
            with self.subTest(x=x, u=u), self.assertRaises(ValueError):
                evaluar_candidatos(x, u, PRINCIPAL.densidad, UNIFORME.densidad, 2)
        for f, g in (
            (lambda x: -np.ones_like(x), UNIFORME.densidad),
            (lambda x: np.full_like(x, np.nan), UNIFORME.densidad),
            (PRINCIPAL.densidad, lambda x: np.zeros_like(x)),
            (PRINCIPAL.densidad, lambda x: np.full_like(x, np.inf)),
            (lambda x: 1.0, UNIFORME.densidad),
        ):
            with self.subTest(f=f, g=g), self.assertRaises(ValueError):
                evaluar_candidatos([0.5], [0.3], f, g, 2)

    def test_flujos_distintos(self):
        rng = np.random.default_rng(42)
        with self.assertRaises(ValueError):
            simular(10, PRINCIPAL, UNIFORME, 2, rng, rng)

    def test_eficiencia_con_tolerancia_binomial(self):
        # Desviación típica de NA/N = sqrt(p*(1-p)/N).
        # Seis desviaciones + un candidato: margen amplio, con semilla fija.
        n = 100000
        for objetivo, propuesta, m in (
            (PRINCIPAL, UNIFORME, 2), (COMPLEMENTARIA, UNIFORME, 3),
            (PRINCIPAL, ALTERNATIVA, 4/3),
        ):
            with self.subTest(objetivo=objetivo, propuesta=propuesta):
                r = simular(n, objetivo, propuesta, m, *flujos(2026))
                p = 1/m
                tolerancia = 6*np.sqrt(p*(1-p)/n) + 1/n
                self.assertLess(abs(r.n_aceptados/n-p), tolerancia)


if __name__ == "__main__":
    unittest.main()
