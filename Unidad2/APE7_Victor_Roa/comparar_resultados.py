"""Valida datos y mediciones reales de ambos lenguajes antes de consolidarlos."""

import argparse
import math
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent / "python"))
from generador import A, C, M, primeros_valores
from monte_carlo import TAMANOS

RAIZ = Path(__file__).resolve().parent
TOLERANCIA = 1e-14


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def leer(ruta):
    return pd.read_csv(ruta, float_precision="round_trip")


def validar_lenguaje(carpeta, lenguaje):
    tabla = leer(carpeta / f"resultados_{lenguaje}.csv").sort_values("n").reset_index(drop=True)
    columnas = {"n", "semilla", "dentro", "fuera", "pi_estimado", "error_absoluto", "a", "c", "m",
                "repeticiones", "calentamientos", "tiempo_promedio_ms", "tiempo_mediana_ms", "desviacion_ms"}
    exigir(columnas <= set(tabla.columns), f"Faltan columnas en {lenguaje}.")
    exigir(tuple(tabla.n) == TAMANOS, f"Se requieren exactamente los cuatro tamaños, sin duplicados: {lenguaje}.")
    exigir(np.isfinite(tabla[list(columnas)].to_numpy(dtype=float)).all(), f"Valores no finitos en {lenguaje}.")
    for columna in ("n", "semilla", "dentro", "fuera", "a", "c", "m", "repeticiones", "calentamientos"):
        exigir((tabla[columna] == np.floor(tabla[columna])).all(), f"Enteros inválidos: {columna} en {lenguaje}.")
    exigir(tabla.semilla.nunique() == 1 and 0 <= tabla.semilla.iloc[0] < M, f"Semillas inválidas: {lenguaje}.")
    for nombre, valor in (("a", A), ("c", C), ("m", M)):
        exigir((tabla[nombre] == valor).all(), f"Parámetro {nombre} incorrecto: {lenguaje}.")
    exigir(((tabla.dentro >= 0) & (tabla.fuera >= 0) & (tabla.dentro + tabla.fuera == tabla.n)).all(), f"Conteos inválidos: {lenguaje}.")
    exigir((tabla.repeticiones >= 5).all() and (tabla.calentamientos >= 5).all(), "Faltan repeticiones o calentamientos.")
    exigir(np.allclose(tabla.pi_estimado, 4.0 * (tabla.dentro / tabla.n), rtol=0, atol=TOLERANCIA), "Fórmula de pi incorrecta.")
    exigir(np.allclose(tabla.error_absoluto, abs(math.pi - tabla.pi_estimado), rtol=0, atol=TOLERANCIA), "Error absoluto incorrecto.")
    mediciones = leer(carpeta / f"mediciones_{lenguaje}.csv")
    exigir(set(mediciones.n) == set(TAMANOS), "Tamaños incorrectos en las mediciones.")
    for fila in tabla.itertuples(index=False):
        rep = mediciones[mediciones.n == fila.n]
        exigir(len(rep) == fila.repeticiones and sorted(rep.repeticion) == list(range(1, int(fila.repeticiones) + 1)), "Repeticiones incompletas o duplicadas.")
        for col in ("semilla", "dentro", "fuera", "pi_estimado", "error_absoluto"):
            exigir((rep[col] == getattr(fila, col)).all(), f"Mediciones no reproducibles: {lenguaje}, {col}.")
        t = rep.tiempo_ms.to_numpy()
        exigir(np.isfinite(t).all() and (t > 0).all(), "Tiempos inválidos.")
        for real, registrado in ((np.mean(t), fila.tiempo_promedio_ms),
                                 (np.median(t), fila.tiempo_mediana_ms),
                                 (np.std(t, ddof=1), fila.desviacion_ms)):
            exigir(math.isclose(real, registrado, rel_tol=1e-12, abs_tol=1e-12), "Estadísticas de tiempo incorrectas.")
    secuencia = leer(carpeta / f"secuencia_{lenguaje}.csv")
    esperada = pd.DataFrame(primeros_valores(int(tabla.semilla.iloc[0])))
    exigir(len(secuencia) == 20 and set(esperada.columns) <= set(secuencia.columns), "Se requieren 20 números y sus parámetros.")
    for col in esperada.columns:
        exigir(np.array_equal(secuencia[col].to_numpy(), esperada[col].to_numpy()), f"Secuencia incorrecta: {lenguaje}, {col}.")
    exigir(((secuencia.uniforme >= 0) & (secuencia.uniforme < 1)).all(), "Uniformes fuera de intervalo.")
    return tabla, secuencia


def comparar(carpeta=RAIZ / "resultados"):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    try:
        py, sp = validar_lenguaje(carpeta, "python")
        ja, sj = validar_lenguaje(carpeta, "java")
        for col in ("n", "semilla", "a", "c", "m", "dentro", "fuera", "repeticiones", "calentamientos"):
            exigir(np.array_equal(py[col], ja[col]), f"No coincide {col} entre lenguajes.")
        exigir(np.array_equal(sp.estado, sj.estado) and np.array_equal(sp.uniforme, sj.uniforme), "Las secuencias no coinciden exactamente.")
        for col in ("pi_estimado", "error_absoluto"):
            exigir(np.allclose(py[col], ja[col], atol=TOLERANCIA, rtol=0), f"Diferencia numérica en {col}.")
        tabla = pd.DataFrame({"N": py.n, "pi_estimado": py.pi_estimado,
                              "error_absoluto": py.error_absoluto,
                              "tiempo_python_ms": py.tiempo_promedio_ms,
                              "tiempo_java_ms": ja.tiempo_promedio_ms,
                              "mediana_python_ms": py.tiempo_mediana_ms,
                              "mediana_java_ms": ja.tiempo_mediana_ms,
                              "dentro": py.dentro, "fuera": py.fuera, "semilla": py.semilla})
        tabla["mas_rapido"] = np.where(tabla.tiempo_python_ms < tabla.tiempo_java_ms, "Python",
                                      np.where(tabla.tiempo_java_ms < tabla.tiempo_python_ms, "Java", "Empate"))
        tabla["razon_python_java"] = tabla.tiempo_python_ms / tabla.tiempo_java_ms
        tabla.to_csv(carpeta / "comparacion_resultados.csv", index=False, float_format="%.17g")
        mejor = tabla.loc[tabla.error_absoluto.idxmin()]
        lineas = ["VALIDACIÓN CRUZADA: CORRECTA", f"Semilla: {int(py.semilla.iloc[0])}; a={A}; c={C}; m={M}.",
                  "Cuatro tamaños obligatorios presentes, únicos y ordenados.",
                  "20/20 estados enteros y 20/20 valores normalizados coinciden exactamente.",
                  "Secuencias contrastadas también contra el LCG de referencia en Python.",
                  "Conteos dentro y fuera idénticos para todos los tamaños y repeticiones.",
                  f"Estimaciones de pi y errores iguales con tolerancia absoluta {TOLERANCIA:g} (relativa 0).",
                  "CSV de mediciones verificados: media, mediana, desviación y reproducibilidad.",
                  f"Repeticiones por tamaño: {int(py.repeticiones.iloc[0])}; calentamientos previos: {int(py.calentamientos.iloc[0])} de N=1000000.",
                  f"Menor error: N={int(mejor.N)}, pi={mejor.pi_estimado:.12f}, error={mejor.error_absoluto:.12f}."]
        for fila in tabla.itertuples():
            lineas.append(f"N={fila.N}: menor tiempo promedio en {fila.mas_rapido}; Python={fila.tiempo_python_ms:.6f} ms; Java={fila.tiempo_java_ms:.6f} ms.")
        lineas.append("Los tiempos corresponden a esta ejecución y dependen del hardware, versiones, JIT, carga y metodología.")
        texto = "\n".join(lineas) + "\n"
        (carpeta / "validacion_cruzada.txt").write_text(texto, encoding="utf-8")
        print(texto)
        return tabla
    except (ValueError, KeyError, OSError, TypeError) as error:
        (carpeta / "validacion_cruzada.txt").write_text(f"VALIDACIÓN CRUZADA: ERROR\n{error}\n", encoding="utf-8")
        (carpeta / "comparacion_resultados.csv").unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resultados", type=Path, default=RAIZ / "resultados")
    args = parser.parse_args()
    try:
        comparar(args.resultados)
    except (ValueError, KeyError, OSError, TypeError) as error:
        parser.exit(1, f"Validación fallida: {error}\n")
