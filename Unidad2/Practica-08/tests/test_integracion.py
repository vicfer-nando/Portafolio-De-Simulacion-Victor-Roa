"""Ejecución real en una copia aislada y verificación de sus resultados."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import matplotlib.image as mpimg
import numpy as np
import pandas as pd


class TestIntegracion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporal = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporal.cleanup)
        cls.raiz = Path(cls.temporal.name)
        proyecto = Path(__file__).resolve().parents[1]
        shutil.copy2(proyecto / "main.py", cls.raiz / "main.py")
        shutil.copytree(proyecto / "simulacion", cls.raiz / "simulacion",
                        ignore=shutil.ignore_patterns("__pycache__"))
        cls.entorno = dict(os.environ, MPLCONFIGDIR=str(cls.raiz / "cache"),
                           MPLBACKEND="Agg", PYTHONIOENCODING="utf-8")
        cls.ejecucion = subprocess.run(
            [sys.executable, "main.py"], cwd=cls.raiz, env=cls.entorno,
            capture_output=True, text=True, encoding="utf-8", timeout=120,
        )
        if cls.ejecucion.returncode:
            raise AssertionError(cls.ejecucion.stdout + cls.ejecucion.stderr)
        cls.salida = cls.raiz / "resultados"

    def test_ejecucion_completa_automatica_e_independiente(self):
        self.assertEqual(self.ejecucion.returncode, 0)
        for actividad in range(1, 6):
            self.assertIn(f"Actividad {actividad}", self.ejecucion.stdout)
        self.assertIn("10,000", self.ejecucion.stdout)
        self.assertIn("Interpretación", self.ejecucion.stdout)

    def test_csv_muestras_y_transformacion(self):
        datos = pd.read_csv(self.salida / "muestras_generadas.csv")
        self.assertEqual(datos.shape, (10_000, 4))
        self.assertEqual(list(datos.columns), ["uniforme", "exponencial_lambda_0.5",
                                              "exponencial_lambda_1.0", "exponencial_lambda_2.0"])
        uniformes = datos["uniforme"].to_numpy()
        self.assertTrue(np.all((uniformes > 0) & (uniformes < 1)))
        for tasa in (0.5, 1.0, 2.0):
            muestra = datos[f"exponencial_lambda_{tasa:.1f}"].to_numpy()
            np.testing.assert_allclose(muestra, -np.log1p(-uniformes) / tasa,
                                       rtol=1e-10, atol=1e-14)
            self.assertTrue(np.all(np.isfinite(muestra) & (muestra >= 0)))

    def test_csv_estadisticas_derivadas_de_las_muestras(self):
        datos = pd.read_csv(self.salida / "muestras_generadas.csv")
        tabla = pd.read_csv(self.salida / "comparacion_estadistica.csv")
        self.assertEqual(tabla.shape, (3, 7))
        for _, fila in tabla.iterrows():
            tasa = fila["Lambda"]
            muestra = datos[f"exponencial_lambda_{tasa:.1f}"].to_numpy()
            self.assertAlmostEqual(fila["Media experimental"], np.mean(muestra), places=12)
            self.assertAlmostEqual(fila["Varianza experimental"], np.var(muestra, ddof=0), places=12)
            self.assertAlmostEqual(fila["Media teórica"], 1 / tasa)
            self.assertAlmostEqual(fila["Varianza teórica"], 1 / tasa**2)
            for medida in ("media", "varianza"):
                experimental = fila[f"{medida.capitalize()} experimental"]
                teorico = fila[f"{medida.capitalize()} teórica"]
                self.assertAlmostEqual(fila[f"Error porcentual de la {medida} (%)"],
                                       abs(experimental - teorico) / abs(teorico) * 100, places=10)

    def test_png_validos_y_resolucion(self):
        for nombre in ("histograma_uniforme.png", "histograma_exponencial.png", "comparacion_lambda.png"):
            with self.subTest(nombre=nombre):
                ruta = self.salida / nombre
                self.assertTrue(ruta.is_file())
                self.assertGreater(ruta.stat().st_size, 10_000)
                imagen = mpimg.imread(ruta)
                self.assertGreaterEqual(imagen.shape[0], 900)
                self.assertGreaterEqual(imagen.shape[1], 1600)
                self.assertGreater(float(np.std(imagen)), 0.05)

    def test_configuracion_registra_semilla_y_backend(self):
        config = json.loads((self.salida / "configuracion.json").read_text(encoding="utf-8"))
        self.assertEqual(config["n"], 10_000)
        self.assertEqual(config["semilla"], 42)
        self.assertEqual(config["tasas"], [0.5, 1.0, 2.0])
        self.assertEqual(config["ddof"], 0)
        self.assertEqual(config["backend"].lower(), "agg")

    def test_opciones_personalizadas_y_reproducibilidad(self):
        argumentos = [sys.executable, "main.py", "--n", "37", "--semilla", "19", "--salida", "otra_salida"]
        for _ in range(2):
            resultado = subprocess.run(argumentos, cwd=self.raiz, env=self.entorno,
                                       capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            actual = (self.raiz / "otra_salida" / "muestras_generadas.csv").read_bytes()
            if _ == 0:
                primera = actual
            else:
                self.assertEqual(primera, actual)
        datos = pd.read_csv(self.raiz / "otra_salida" / "muestras_generadas.csv")
        self.assertEqual(datos.shape, (37, 4))
        np.testing.assert_allclose(datos["uniforme"], np.random.Generator(np.random.PCG64(19)).random(37))

    def test_argumentos_invalidos(self):
        for argumentos in (("--n", "0"), ("--n", "2.5"), ("--semilla", "-1")):
            resultado = subprocess.run([sys.executable, "main.py", *argumentos],
                                       cwd=self.raiz, env=self.entorno, capture_output=True,
                                       text=True, encoding="utf-8", timeout=30)
            self.assertEqual(resultado.returncode, 2)
            self.assertIn("error", resultado.stderr.lower())


if __name__ == "__main__":
    unittest.main()
