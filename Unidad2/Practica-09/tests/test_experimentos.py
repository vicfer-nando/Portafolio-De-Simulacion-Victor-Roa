"""Reproducibilidad entre experimentos e integración real por la consola."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import matplotlib.image as mpimg
import numpy as np
import pandas as pd

from simulacion.experimentos import ARCHIVOS_ESPERADOS, ejecutar_experimentos, tabla_eficiencias

RAIZ = Path(__file__).resolve().parents[1]


class TestExperimentos(unittest.TestCase):
    def test_reproducibilidad_completa_y_semillas_distintas(self):
        a = ejecutar_experimentos(42)
        b = ejecutar_experimentos(42)
        c = ejecutar_experimentos(43)
        self.assertEqual(len(a.todos), 8)
        self.assertEqual(sum(r.n for r in a.todos), 52000)
        for ra, rb, rc in zip(a.todos, b.todos, c.todos):
            with self.subTest(experimento=ra.identificador):
                for campo in ("x", "u", "razon", "aceptado"):
                    np.testing.assert_array_equal(getattr(ra, campo), getattr(rb, campo))
                self.assertFalse(np.array_equal(ra.x, rc.x))
                self.assertFalse(np.array_equal(ra.u, rc.u))
        self.assertEqual(a.configuracion, b.configuracion)

    def test_no_reutiliza_prefijos_y_claves_de_flujos(self):
        ejecucion = ejecutar_experimentos(42)
        for i, r in enumerate(ejecucion.todos):
            self.assertFalse(np.array_equal(r.x, r.u))
            for otro in ejecucion.todos[i+1:]:
                n = min(r.n, otro.n)
                self.assertFalse(np.array_equal(r.x[:n], otro.x[:n]))
                self.assertFalse(np.array_equal(r.u[:n], otro.u[:n]))
        claves = [tuple(info[campo]) for info in ejecucion.configuracion["experimentos"] for campo in ("clave_X", "clave_U")]
        self.assertEqual(len(set(claves)), 16)

    def test_validacion_configuracion(self):
        for semilla in (-1, 1.5, True, "42"):
            with self.subTest(semilla=semilla), self.assertRaises(ValueError):
                ejecutar_experimentos(semilla)
        for tamanos in ((), (0,), (10, 10)):
            with self.subTest(tamanos=tamanos), self.assertRaises(ValueError):
                ejecutar_experimentos(tamanos=tamanos)

    def test_tabla_eficiencias(self):
        ejecucion = ejecutar_experimentos(9, (30, 60), 20)
        tabla = tabla_eficiencias(ejecucion.principales)
        for fila, r in zip(tabla.to_dict("records"), ejecucion.principales):
            self.assertEqual(fila["Número de candidatos"], r.n)
            self.assertEqual(fila["Aceptados"] + fila["Rechazados"], r.n)
            self.assertAlmostEqual(fila["Eficiencia experimental (%)"], r.eficiencia)
            self.assertAlmostEqual(fila["Diferencia absoluta (puntos porcentuales)"], abs(r.eficiencia-50))


class TestIntegracionConsola(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporal = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporal.cleanup)
        cls.salida = Path(cls.temporal.name) / "carpeta nueva con espacios" / "resultados"
        entorno = os.environ.copy()
        entorno.pop("DISPLAY", None)
        entorno.pop("WAYLAND_DISPLAY", None)
        entorno["MPLBACKEND"] = "Agg"
        entorno["PYTHONIOENCODING"] = "utf-8"
        cls.proceso = subprocess.run(
            [sys.executable, str(RAIZ / "main.py"), "--salida", str(cls.salida)],
            cwd=cls.temporal.name, env=entorno, text=True, encoding="utf-8", capture_output=True, timeout=120,
        )
        if cls.proceso.returncode:
            raise AssertionError(cls.proceso.stdout + cls.proceso.stderr)

    def test_consola_sin_escritorio_y_desde_otro_directorio(self):
        self.assertEqual(self.proceso.returncode, 0)
        self.assertIn("Semilla: 42", self.proceso.stdout)
        self.assertIn("52000", self.proceso.stdout)
        self.assertIn("Primeros 10", self.proceso.stdout)
        self.assertIn("75", self.proceso.stdout)

    def test_todos_los_archivos_y_png_decodificables(self):
        self.assertEqual({p.name for p in self.salida.iterdir()}, set(ARCHIVOS_ESPERADOS))
        for nombre in ARCHIVOS_ESPERADOS:
            with self.subTest(nombre=nombre):
                archivo = self.salida / nombre
                self.assertGreater(archivo.stat().st_size, 0)
                if archivo.suffix == ".png":
                    self.assertEqual(archivo.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
                    imagen = mpimg.imread(archivo)
                    self.assertGreaterEqual(imagen.shape[0], 900)
                    self.assertGreaterEqual(imagen.shape[1], 1800)
                    self.assertGreater(float(imagen.std()), 0.05)

    def test_json_registra_diseno_y_constantes(self):
        config = json.loads((self.salida / "configuracion.json").read_text(encoding="utf-8"))
        self.assertEqual(config["semilla"], 42)
        self.assertEqual(config["tamanos_principales"], [1000, 5000, 10000])
        self.assertEqual(config["generador"], "PCG64")
        self.assertEqual([r["M"] for r in config["experimentos"]], [2, 2, 2, 3, 3, 3, 2, 4/3])

    def test_csv_auditoria_de_todos_los_candidatos(self):
        muestras = pd.read_csv(self.salida / "muestras_generadas.csv", float_precision="round_trip")
        self.assertEqual(muestras.shape, (52000, 9))
        esperado = ejecutar_experimentos(42)
        for r in esperado.todos:
            with self.subTest(experimento=r.identificador):
                tabla = muestras[muestras["experimento"] == r.identificador]
                self.assertEqual(len(tabla), r.n)
                np.testing.assert_array_equal(tabla["numero_candidato"], np.arange(1, r.n+1))
                self.assertTrue((tabla["numero_candidatos"] == r.n).all())
                for columna, valores in (("X", r.x), ("U", r.u), ("razon_aceptacion", r.razon)):
                    np.testing.assert_array_equal(tabla[columna], valores)
                np.testing.assert_array_equal(tabla["estado"] == "aceptado", tabla["U"] <= tabla["razon_aceptacion"])

    def test_csv_resumen_y_estadisticas(self):
        esperado = ejecutar_experimentos(42)
        for nombre, grupo in (
            ("resultados_principal.csv", esperado.principales),
            ("resultados_complementaria.csv", esperado.complementarias),
            ("comparacion_propuestas.csv", esperado.propuestas),
        ):
            with self.subTest(nombre=nombre):
                tabla = pd.read_csv(self.salida / nombre)
                self.assertEqual(len(tabla), len(grupo))
                np.testing.assert_array_equal(tabla["Aceptados"], [r.n_aceptados for r in grupo])
                np.testing.assert_array_equal(tabla["Aceptados"] + tabla["Rechazados"], tabla["Número de candidatos"])
        estadisticas = pd.read_csv(self.salida / "comparacion_estadistica.csv")
        self.assertEqual(len(estadisticas), 8)
        self.assertFalse(estadisticas.isna().any().any())
        self.assertTrue(estadisticas["KS valor p"].between(0, 1).all())

    def test_argumentos_invalidos_y_ayuda(self):
        for argumentos, codigo in ((["--semilla", "-1"], 2), (["--semilla", "1.5"], 2), (["--help"], 0)):
            with self.subTest(argumentos=argumentos):
                proceso = subprocess.run([sys.executable, str(RAIZ / "main.py"), *argumentos],
                                         capture_output=True, timeout=30)
                self.assertEqual(proceso.returncode, codigo)


if __name__ == "__main__":
    unittest.main()
