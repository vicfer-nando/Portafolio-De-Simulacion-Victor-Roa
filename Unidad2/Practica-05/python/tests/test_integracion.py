"""Ejecuta una copia publicable en una carpeta temporal, sin tocar los ejemplos."""

import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import matplotlib.image as mpimg

RAIZ = Path(__file__).resolve().parents[2]


class Integracion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('javac') or not shutil.which('java'):
            raise RuntimeError('La integración requiere Java JDK 17 o posterior')
        cls.temporal = tempfile.TemporaryDirectory(prefix='practica05-')
        cls.addClassCleanup(cls.temporal.cleanup)
        cls.copia = Path(cls.temporal.name) / 'proyecto publicable con espacios'
        cls.copia.mkdir()
        for nombre in ['python', 'java', 'scripts', 'docs', '.github']:
            shutil.copytree(RAIZ / nombre, cls.copia / nombre,
                            ignore=shutil.ignore_patterns('__pycache__', 'build'))
        for nombre in ['README.md', 'requirements.txt', '.gitignore', '.gitattributes']:
            shutil.copy2(RAIZ / nombre, cls.copia / nombre)
        cls.compilacion = cls.copia / 'java/build'
        cls.compilacion.mkdir()
        cls.ejecutar(['javac', '-encoding', 'UTF-8', '-d', str(cls.compilacion),
                      *map(str, (cls.copia / 'java/src').glob('*.java')),
                      str(cls.copia / 'java/tests/PruebasLCG.java')])
        cls.ejecutar([sys.executable, 'python/main.py'])
        cls.ejecutar(['java', '-Djava.awt.headless=true', '-cp', str(cls.compilacion), 'Main'])
        cls.ejecutar([sys.executable, 'scripts/comparar_resultados.py'])

    @classmethod
    def ejecutar(cls, argumentos, esperado=0):
        entorno = dict(os.environ, MPLBACKEND='Agg', PYTHONUTF8='1')
        resultado = subprocess.run(argumentos, cwd=cls.copia, env=entorno,
                                   capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
        if resultado.returncode != esperado:
            raise AssertionError(f"Comando fallido: {argumentos}\n{resultado.stdout}\n{resultado.stderr}")
        return resultado

    def test_secuencias_completas_y_estadisticas(self):
        resultados = self.copia / 'resultados'
        with (resultados / 'comparacion/comparacion_completa.csv').open(encoding='utf-8', newline='') as archivo:
            filas = list(csv.DictReader(archivo))
        self.assertEqual(len(filas), 20000)
        self.assertEqual({int(f['semilla']) for f in filas}, {12345, 54321})
        self.assertTrue(all(f['coincidencia'] == 'sí' and int(f['x_python']) == int(f['x_java'])
                            and float(f['u_python']) == float(f['u_java']) for f in filas))
        with (resultados / 'comparacion/comparacion_estadistica.csv').open(encoding='utf-8', newline='') as archivo:
            estadisticas = list(csv.DictReader(archivo))
        self.assertEqual(len(estadisticas), 18)
        self.assertTrue(all(f['coincidencia'] == 'sí' for f in estadisticas))
        with (resultados / 'comparacion/primeras_20_observaciones.csv').open(encoding='utf-8', newline='') as archivo:
            self.assertEqual(len(list(csv.DictReader(archivo))), 40)

    def test_salidas_e_imagenes(self):
        for lenguaje in ['python', 'java']:
            carpeta = self.copia / 'resultados' / lenguaje
            for nombre in ['estadisticas.csv', 'configuracion.csv', 'analisis_periodo.txt',
                           'secuencia_semilla_12345.csv', 'secuencia_semilla_54321.csv']:
                self.assertTrue((carpeta / nombre).is_file(), nombre)
            for nombre in ['secuencia.png', 'histograma.png', 'dispersion.png', 'comparacion_semillas.png',
                           'semilla_54321/secuencia.png', 'semilla_54321/histograma.png', 'semilla_54321/dispersion.png']:
                imagen = mpimg.imread(carpeta / nombre)
                self.assertGreaterEqual(imagen.shape[1], 1000)
                self.assertGreaterEqual(imagen.shape[0], 800)
        imagen = mpimg.imread(self.copia / 'resultados/comparacion/comparacion_python_java.png')
        self.assertGreaterEqual(imagen.shape[1], 1000)

    def test_argumentos_y_muestras_minimas(self):
        programas = [[sys.executable, 'python/main.py'],
                     ['java', '-Djava.awt.headless=true', '-cp', str(self.compilacion), 'Main']]
        for lenguaje, programa in zip(['python', 'java'], programas):
            self.ejecutar(programa + ['--cantidad', '0'], esperado=2)
            self.ejecutar(programa + ['--semilla', '4294967296'], esperado=2)
            self.ejecutar(programa + ['--semilla-alternativa', '12345'], esperado=2)
            self.ejecutar(programa + ['--semilla', '7', '--semilla-alternativa', '8', '--cantidad', '1',
                                      '--salida', str(self.copia / 'muestra minima' / lenguaje)])
        self.ejecutar([sys.executable, 'scripts/comparar_resultados.py',
                       '--python', 'muestra minima/python', '--java', 'muestra minima/java',
                       '--salida', 'muestra minima/comparacion'])

    def test_comparador_rechaza_diferencias(self):
        ruta = self.copia / 'resultados/java/secuencia_semilla_12345.csv'
        original = ruta.read_text(encoding='utf-8')
        try:
            ruta.write_text(original.replace('87628868', '87628869', 1), encoding='utf-8')
            resultado = self.ejecutar([sys.executable, 'scripts/comparar_resultados.py',
                                       '--salida', 'comparacion alterada'], esperado=1)
            self.assertIn('primera diferencia=1', resultado.stdout)
            ruta.write_text('\n'.join(original.splitlines()[:-1]) + '\n', encoding='utf-8')
            self.ejecutar([sys.executable, 'scripts/comparar_resultados.py', '--salida', 'comparacion truncada'], esperado=1)
        finally:
            ruta.write_text(original, encoding='utf-8')

    def test_pruebas_java(self):
        resultado = self.ejecutar(['java', '-Djava.awt.headless=true', '-cp', str(self.compilacion), 'PruebasLCG'])
        self.assertIn('Pruebas Java correctas', resultado.stdout)


if __name__ == '__main__':
    unittest.main()
