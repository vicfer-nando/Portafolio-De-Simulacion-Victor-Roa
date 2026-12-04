"""Aplicación de consola independiente para la Práctica N.º 05."""

import argparse
import csv
from pathlib import Path
from lcg import A, C, M, GeneradorLCG, validar_n
from estadisticas import calcular
from periodo import informe
from graficas import graficar_secuencia, comparar_semillas

RAIZ = Path(__file__).resolve().parents[1]


def exportar_secuencia(ruta, estados, m=M):
    with Path(ruta).open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["observacion", "x", "u"])
        escritor.writerows((i, x, format(x / m, ".17g")) for i, x in enumerate(estados, 1))


def ejecutar(semilla, alternativa, n, salida):
    validar_n(n)
    if semilla == alternativa:
        raise ValueError("Las dos semillas deben ser distintas")
    # Valida todos los argumentos antes de escribir resultados.
    generadores = {s: GeneradorLCG(s) for s in (semilla, alternativa)}
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    print(f"Práctica N.º 05 - Python\na={A}; c={C}; m={M}; N={n}; semillas={semilla}, {alternativa}")
    experimentos, normalizados, resumen = {}, {}, []
    for s, g in generadores.items():
        estados = g.generar(n)
        valores = [x / M for x in estados]
        experimentos[s], normalizados[s] = estados, valores
        exportar_secuencia(salida / f"secuencia_semilla_{s}.csv", estados)
        estadistica = dict(semilla=s, **calcular(valores))
        resumen.append(estadistica)
        print(f"\nSemilla {s}: primeras {min(20,n)} observaciones (X0 no se incluye)")
        for i, x in enumerate(estados[:20], 1):
            print(f"{i:3d}  X={x:10d}  U={x / M:.17g}")
        for clave, valor in estadistica.items():
            print(f"  {clave}: {valor if valor is not None else 'no definida'}")
        graficar_secuencia(valores, s, salida if s == semilla else salida / f"semilla_{s}")
    with (salida / "estadisticas.csv").open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=resumen[0].keys())
        escritor.writeheader()
        escritor.writerows(resumen)
    with (salida / "configuracion.csv").open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["a", "c", "m", "semilla", "observaciones"])
        escritor.writerows((A, C, M, s, n) for s in generadores)
    texto = informe(experimentos)
    (salida / "analisis_periodo.txt").write_text(texto, encoding="utf-8")
    comparar_semillas(normalizados, salida)
    print("\n" + texto)
    coincidencias = sum(x == y for x, y in zip(*experimentos.values()))
    print(f"Comparación de semillas: {coincidencias}/{n} estados iguales en la misma posición.")
    print("Las semillas comienzan en posiciones diferentes del mismo ciclo; no garantizan independencia.")
    print("Referencia continua: media=0.5; varianza=1/12; desviación=sqrt(1/12).")
    print("Los valores están en una rejilla discreta. Momentos cercanos a la referencia no prueban calidad ni independencia.")
    print(f"Resultados: {salida}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semilla", type=int, default=12345)
    parser.add_argument("--semilla-alternativa", type=int, default=54321)
    parser.add_argument("--cantidad", type=int, default=10000)
    parser.add_argument("--salida", type=Path, default=RAIZ / "resultados" / "python")
    args = parser.parse_args()
    try:
        ejecutar(args.semilla, args.semilla_alternativa, args.cantidad, args.salida)
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
