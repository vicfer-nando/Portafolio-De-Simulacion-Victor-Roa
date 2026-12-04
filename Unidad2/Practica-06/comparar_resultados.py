"""Valida los CSV de ambos lenguajes y genera la tabla y el informe reales."""

import argparse
import csv
import math
from pathlib import Path
from statistics import median

from scipy.stats import chisquare, kstest

from informe import escribir_informe
from python.lcg import Parametros, generar

RAIZ = Path(__file__).resolve().parent
TOL_ESTADISTICO = 1e-12
TOL_P_CHI = 1e-10
TOL_P_KS = 1e-7  # SciPy y Pelz-Good usan métodos numéricos diferentes para N finito.


def leer(ruta):
    with ruta.open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    if not filas:
        raise ValueError(f"CSV vacío: {ruta}")
    return filas


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def cercano(actual, esperado, tolerancia, mensaje):
    exigir(math.isfinite(actual) and abs(actual - esperado) <= tolerancia,
           f"{mensaje}: {actual} frente a {esperado} (tolerancia {tolerancia})")


def escribir_csv(ruta, filas):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)


def contar_pi_referencia(config, n):
    # Referencia por pasos enteros, independiente de ambos módulos de benchmark.
    estado = config.semilla
    dentro = 0
    for _ in range(n):
        coordenadas = []
        for _ in range(2):
            estado = (config.a * estado + config.c) % config.m
            coordenadas.append(estado / config.m)
        dentro += coordenadas[0] ** 2 + coordenadas[1] ** 2 <= 1
    return dentro


def comparar(carpeta_python, carpeta_java, destino, informe):
    carpetas = (carpeta_python, carpeta_java)
    parametros = [leer(c / "parametros.csv") for c in carpetas]
    pruebas = [leer(c / "pruebas.csv") for c in carpetas]
    frecuencias = [leer(c / "frecuencias.csv") for c in carpetas]
    controles, detalles = [], []
    for filas in parametros + pruebas:
        exigir([f["configuracion"] for f in filas] == ["principal", "deficiente"],
               "Faltan configuraciones o hay filas duplicadas")
    exigir(parametros[0] == parametros[1], "Los parámetros de Python y Java no coinciden")
    for k, nombre in enumerate(("principal", "deficiente")):
        meta = parametros[0][k]
        config = Parametros(*(int(meta[campo]) for campo in ("semilla", "a", "c", "m")))
        n = int(meta["n"])
        exigir(n >= 50 and float(meta["alpha"]) == 0.05 and int(meta["intervalos"]) == 10,
               "N, alpha o intervalos incorrectos")
        secuencias = [leer(c / f"secuencia_{nombre}.csv") for c in carpetas]
        estados_referencia, valores = generar(config, n)
        for lenguaje, secuencia in zip(("Python", "Java"), secuencias):
            exigir(len(secuencia) == n, f"Cantidad de estados incorrecta: {lenguaje}/{nombre}")
            for i, fila in enumerate(secuencia):
                exigir(int(fila["indice"]) == i + 1, "Índice de secuencia incorrecto")
                exigir(int(fila["estado"]) == estados_referencia[i], "Estado entero diferente")
                u = float(fila["u"])
                exigir(math.isfinite(u) and 0 <= u < 1 and u == valores[i],
                       f"Normalización diferente: {lenguaje}/{nombre}/{i + 1}")
        observadas = [0] * 10
        for valor in valores:
            observadas[min(int(valor * 10), 9)] += 1
        referencia_chi = chisquare(observadas, [n / 10] * 10)
        referencia_ks = kstest(valores, "uniform", method="exact")
        ordenados = sorted(valores)
        d_mas = max((i + 1) / n - x for i, x in enumerate(ordenados))
        d_menos = max(x - i / n for i, x in enumerate(ordenados))
        for j, lenguaje in enumerate(("Python", "Java")):
            resultado = pruebas[j][k]
            exigir(int(resultado["n"]) == n and int(resultado["gl"]) == 9, "N o gl incorrectos")
            for campo, referencia in (("chi2", referencia_chi.statistic), ("ks", referencia_ks.statistic),
                                      ("d_mas", d_mas), ("d_menos", d_menos)):
                cercano(float(resultado[campo]), referencia, TOL_ESTADISTICO, f"{lenguaje}/{campo}")
            for campo, referencia, tol in (("p_chi", referencia_chi.pvalue, TOL_P_CHI),
                                           ("p_ks", referencia_ks.pvalue, TOL_P_KS)):
                p = float(resultado[campo])
                exigir(math.isfinite(p) and 0 <= p <= 1, "Valor p inválido")
                cercano(p, referencia, tol, f"{lenguaje}/{campo}")
                decision = "no se rechaza H0" if referencia >= 0.05 else "se rechaza H0"
                exigir(resultado["decision_" + campo[2:]] == decision, "Decisión incoherente")
            filas_frecuencia = [f for f in frecuencias[j] if f["configuracion"] == nombre]
            exigir(len(filas_frecuencia) == 10, "Faltan intervalos")
            for i, fila in enumerate(filas_frecuencia):
                exigir(float(fila["inferior"]) == i / 10
                       and float(fila["superior_excluido"]) == (i + 1) / 10
                       and int(fila["observada"]) == observadas[i]
                       and float(fila["esperada"]) == n / 10, "Frecuencias o intervalos incorrectos")
        exigir(pruebas[0][k]["decision_chi"] == pruebas[1][k]["decision_chi"]
               and pruebas[0][k]["decision_ks"] == pruebas[1][k]["decision_ks"], "Decisiones diferentes")
        diferencia_p = abs(float(pruebas[0][k]["p_ks"]) - float(pruebas[1][k]["p_ks"]))
        controles.append({"requisito": f"LCG y pruebas: {nombre}", "resultado": "OK",
                          "detalle": f"{n} estados y U exactos; frecuencias, estadísticos, p y decisiones verificados"})
        detalles.append({"nombre": nombre, "parametros": meta, "python": pruebas[0][k],
                         "java": pruebas[1][k], "observadas": observadas, "diferencia_p_ks": diferencia_p})
    for lenguaje, filas in zip(("Python", "Java"), frecuencias):
        exigir(len(filas) == 20, f"Filas de frecuencia inesperadas: {lenguaje}")

    benchmarks = [leer(c / "benchmark.csv") for c in carpetas]
    mediciones = [leer(c / "mediciones.csv") for c in carpetas]
    tabla = []
    config = Parametros(*(int(parametros[0][0][campo]) for campo in ("semilla", "a", "c", "m")))
    for filas in benchmarks:
        exigir([int(f["n"]) for f in filas] == [1000, 10000, 100000, 1000000], "Tamaños de benchmark incorrectos")
    for i, n in enumerate((1000, 10000, 100000, 1000000)):
        dentro = contar_pi_referencia(config, n)
        pi = 4.0 * dentro / n
        for j in range(2):
            fila = benchmarks[j][i]
            exigir(int(fila["dentro"]) == dentro and 0 <= dentro <= n, "Conteo Monte Carlo diferente")
            cercano(float(fila["pi_estimado"]), pi, 0, "π estimado")
            cercano(float(fila["error_absoluto"]), abs(pi - math.pi), 1e-15, "Error de π")
            exigir(int(fila["repeticiones"]) == 5 and int(fila["calentamientos"]) == 3, "Protocolo de tiempos diferente")
            corridas = [f for f in mediciones[j] if int(f["n"]) == n]
            exigir([int(f["repeticion"]) for f in corridas] == [1, 2, 3, 4, 5], "Mediciones incompletas")
            tiempos = [float(f["tiempo_s"]) for f in corridas]
            exigir(all(math.isfinite(t) and t > 0 for t in tiempos), "Tiempo inválido")
            cercano(float(fila["tiempo_s"]), median(tiempos), 1e-15, "Mediana de tiempos")
        tabla.append({"n": n, "pi_estimado": pi, "error_absoluto": abs(pi - math.pi),
                      "tiempo_python_s": float(benchmarks[0][i]["tiempo_s"]),
                      "tiempo_java_s": float(benchmarks[1][i]["tiempo_s"])})
        controles.append({"requisito": f"Monte Carlo N={n}", "resultado": "OK",
                          "detalle": f"{dentro} puntos dentro; mismo π y error; cinco mediciones y mediana verificadas"})
    exigir(all(len(filas) == 20 for filas in mediciones), "Mediciones duplicadas o inesperadas")
    escribir_csv(destino / "tabla_comparativa.csv", tabla)
    escribir_csv(destino / "validacion.csv", controles)
    encabezado = "| N | π estimado | Error absoluto | Tiempo Python (s) | Tiempo Java (s) |\n|---:|---:|---:|---:|---:|"
    tabla_md = encabezado + "\n" + "\n".join(
        f"| {f['n']:,} | {f['pi_estimado']:.8f} | {f['error_absoluto']:.8f} | "
        f"{f['tiempo_python_s']:.9f} | {f['tiempo_java_s']:.9f} |" for f in tabla)
    (destino / "tabla_comparativa.md").write_text(tabla_md + "\n", encoding="utf-8")
    escribir_informe(informe, detalles, tabla, tabla_md)
    print(tabla_md)
    print(f"\nValidación correcta: {sum(int(d['parametros']['n']) for d in detalles):,} "
          "estados y valores U por lenguaje; dos configuraciones; cuatro tamaños Monte Carlo.")
    return controles


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path, default=RAIZ / "resultados/python")
    parser.add_argument("--java", type=Path, default=RAIZ / "resultados/java")
    parser.add_argument("--salida", type=Path, default=RAIZ / "resultados/comparacion")
    parser.add_argument("--informe", type=Path, default=RAIZ / "informe_resultados.md")
    args = parser.parse_args()
    try:
        comparar(args.python, args.java, args.salida, args.informe)
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"No se pudo validar: {error}\nEjecute primero ambos programas con los mismos parámetros.\n")


if __name__ == "__main__":
    main()
