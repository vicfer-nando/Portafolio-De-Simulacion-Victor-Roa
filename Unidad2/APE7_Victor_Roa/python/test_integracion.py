"""Pruebas de CLI y de detección de alteraciones sobre exportaciones reales."""

import contextlib
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from comparar_resultados import comparar


class PruebasIntegracion(unittest.TestCase):
    def copia(self, directorio):
        destino = Path(directorio)
        for ruta in (RAIZ / "resultados").glob("*.csv"):
            shutil.copyfile(ruta, destino / ruta.name)
        return destino

    def test_semilla_alternativa_y_ruta_con_espacios(self):
        with tempfile.TemporaryDirectory(prefix="APE 7 semilla 7 ") as directorio:
            opciones = ["--semilla", "7", "--salida", directorio]
            for comando in ([sys.executable, str(RAIZ / "python/main.py"), *opciones],
                            ["java", "-cp", str(RAIZ / "java/bin"), "Main", *opciones]):
                resultado = subprocess.run(comando, capture_output=True, text=True, encoding="utf-8", cwd=RAIZ)
                self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)
            with contextlib.redirect_stdout(io.StringIO()):
                tabla = comparar(directorio)
            self.assertTrue((tabla.semilla == 7).all())
            self.assertEqual(tabla.dentro.tolist()[:3], [809, 7794, 78645])

    def test_rechazo_parametros_cli(self):
        for opciones in (["--semilla", "-1"], ["--semilla", "4294967296"], ["--repeticiones", "4"]):
            for base in ([sys.executable, str(RAIZ / "python/main.py")],
                         ["java", "-cp", str(RAIZ / "java/bin"), "Main"]):
                resultado = subprocess.run([*base, *opciones], capture_output=True, cwd=RAIZ)
                self.assertEqual(resultado.returncode, 2)

    def test_rechaza_tamano_duplicado(self):
        with tempfile.TemporaryDirectory() as directorio:
            destino = self.copia(directorio)
            ruta = destino / "resultados_python.csv"
            datos = pd.read_csv(ruta, float_precision="round_trip")
            datos.loc[1, "n"] = datos.loc[0, "n"]
            datos.to_csv(ruta, index=False, float_format="%.17g")
            with self.assertRaisesRegex(ValueError, "tamaños"):
                comparar(destino)

    def test_rechaza_secuencia_alterada(self):
        with tempfile.TemporaryDirectory() as directorio:
            destino = self.copia(directorio)
            ruta = destino / "secuencia_java.csv"
            datos = pd.read_csv(ruta, float_precision="round_trip")
            datos.loc[0, "estado"] += 1
            datos.to_csv(ruta, index=False, float_format="%.17g")
            with self.assertRaisesRegex(ValueError, "Secuencia incorrecta"):
                comparar(destino)

    def test_rechaza_media_sin_respaldo(self):
        with tempfile.TemporaryDirectory() as directorio:
            destino = self.copia(directorio)
            ruta = destino / "resultados_python.csv"
            datos = pd.read_csv(ruta, float_precision="round_trip")
            datos.loc[0, "tiempo_promedio_ms"] *= 2
            datos.to_csv(ruta, index=False, float_format="%.17g")
            with self.assertRaisesRegex(ValueError, "Estadísticas de tiempo incorrectas"):
                comparar(destino)


if __name__ == "__main__":
    unittest.main(verbosity=2, testRunner=unittest.TextTestRunner(stream=sys.stdout, verbosity=2))
