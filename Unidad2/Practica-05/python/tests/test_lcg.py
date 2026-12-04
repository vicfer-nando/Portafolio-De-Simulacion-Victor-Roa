"""Pruebas deterministas del algoritmo y de sus fundamentos estadísticos."""

import csv
import math
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lcg import GeneradorLCG, A, C, M
from estadisticas import calcular
from periodo import hull_dobell, detectar_ciclo
from main import exportar_secuencia


class PruebasLCG(unittest.TestCase):
    def test_referencia_y_formula(self):
        g = GeneradorLCG()
        referencia = [87628868, 71072467, 2332836374, 2726892157, 3908547000]
        self.assertEqual(g.generar(5), referencia)
        anterior = 12345
        for x in GeneradorLCG().generar(10000):
            self.assertEqual(x, (A * anterior + C) % M)
            anterior = x

    def test_cantidad_rangos_y_repeticiones(self):
        for semilla in [12345, 54321]:
            xs = GeneradorLCG(semilla).generar(10000)
            self.assertEqual(len(xs), 10000)
            self.assertEqual(len(set(xs)), 10000)
            self.assertTrue(all(0 <= x < M and 0 <= x / M < 1 for x in xs))

    def test_reproducibilidad_semillas_y_reinicio(self):
        g = GeneradorLCG()
        xs = g.generar(10000)
        self.assertEqual(xs, GeneradorLCG().generar(10000))
        self.assertNotEqual(xs, GeneradorLCG(54321).generar(10000))
        g.reiniciar()
        self.assertEqual(g.generar(10000), xs)
        g.reiniciar()
        self.assertEqual(g.siguiente_normalizado(), xs[0] / M)

    def test_validacion(self):
        for kwargs in [dict(semilla=-1), dict(semilla=M), dict(m=1), dict(m=M+1),
                       dict(a=-1), dict(a=M), dict(c=-1), dict(c=M),
                       dict(a=M-1), dict(semilla=1.5), dict(semilla=True)]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                GeneradorLCG(**kwargs)
        for n in [0, -1, 1_000_001, True, 1.5]:
            with self.subTest(n=n), self.assertRaises(ValueError):
                GeneradorLCG().generar(n)

    def test_estadistica_conocida(self):
        r = calcular([0, .25, .5, .75])
        self.assertEqual(r['cantidad'], 4)
        self.assertEqual(r['minimo'], 0)
        self.assertEqual(r['maximo'], .75)
        self.assertEqual(r['media'], .375)
        self.assertEqual(r['varianza'], .078125)
        self.assertEqual(r['desviacion'], math.sqrt(.078125))
        self.assertEqual(r['error_media_pct'], 25)
        self.assertAlmostEqual(r['error_varianza_pct'], 6.25)
        self.assertAlmostEqual(r['correlacion'], 1)
        self.assertIsNone(calcular([.2])['correlacion'])
        self.assertIsNone(calcular([.2, .2, .2])['correlacion'])
        for valores in [[], [math.nan], [math.inf]]:
            with self.assertRaises(ValueError):
                calcular(valores)

    def test_hull_dobell(self):
        r = hull_dobell()
        self.assertEqual(r['primos'], [2])
        self.assertEqual(r['condiciones'], (True, True, True))
        self.assertTrue(r['completo'])
        self.assertTrue(hull_dobell(5, 1, 16)['completo'])
        self.assertFalse(hull_dobell(2, 0, 16)['completo'])
        self.assertEqual(hull_dobell(1, 1, 15)['primos'], [3, 5])

    def test_ciclo_completo_y_transitorio(self):
        bueno = detectar_ciclo(5, 1, 16, 0)
        self.assertEqual(bueno['longitud_ciclo'], 16)
        self.assertEqual(bueno['transitorio'], 0)
        self.assertEqual(bueno['estados'][0], bueno['estados'][-1])
        malo = detectar_ciclo(2, 0, 16, 1)
        self.assertEqual(malo, dict(estados=[1, 2, 4, 8, 0, 0], transitorio=4,
                                    inicio_ciclo=0, longitud_ciclo=1))
        with self.assertRaises(ValueError):
            detectar_ciclo(A, C, M, 12345)

    def test_exportacion_csv(self):
        with tempfile.TemporaryDirectory() as temporal:
            ruta = Path(temporal) / 'secuencia.csv'
            exportar_secuencia(ruta, GeneradorLCG().generar(10000))
            with ruta.open(encoding='utf-8', newline='') as archivo:
                filas = list(csv.DictReader(archivo))
            self.assertEqual(len(filas), 10000)
            self.assertEqual(int(filas[0]['x']), 87628868)
            self.assertEqual(float(filas[0]['u']), 87628868 / M)
            self.assertEqual(int(filas[-1]['observacion']), 10000)


if __name__ == '__main__':
    unittest.main()
