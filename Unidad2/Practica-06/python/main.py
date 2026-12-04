"""Ejecuta las actividades y guarda resultados con rutas relativas al proyecto."""

import argparse
import csv
from dataclasses import asdict
from pathlib import Path

from benchmark import medir
from graficos import guardar_ecdf
from lcg import DEFICIENTE, Parametros, generar
from pruebas_estadisticas import ALPHA, INTERVALOS, chi_cuadrado, kolmogorov_smirnov

RAIZ = Path(__file__).resolve().parents[1]


def guardar_csv(ruta, filas):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)


def ejecutar(parametros, n, salida):
    resumen, metadatos, frecuencias = [], [], []
    for nombre, config in (("principal", parametros), ("deficiente", DEFICIENTE)):
        estados, valores = generar(config, n)
        chi, observadas = chi_cuadrado(valores)
        ks = kolmogorov_smirnov(valores)
        resultado = {"configuracion": nombre, "n": n, **chi, **ks}
        resumen.append(resultado)
        metadatos.append({"configuracion": nombre, **asdict(config), "n": n,
                          "alpha": ALPHA, "intervalos": INTERVALOS,
                          "p_ks_metodo": "distribucion_finita_biblioteca"})
        guardar_csv(salida / f"secuencia_{nombre}.csv",
                    [{"indice": i, "estado": estado, "u": valor}
                     for i, (estado, valor) in enumerate(zip(estados, valores), 1)])
        for i, oi in enumerate(observadas):
            frecuencias.append({"configuracion": nombre, "inferior": i / INTERVALOS,
                                "superior_excluido": (i + 1) / INTERVALOS,
                                "observada": oi, "esperada": n / INTERVALOS})
        guardar_ecdf(valores, nombre, salida.parent / "graficos" / f"ecdf_{nombre}.png")
        print(f"\n{nombre}: primeros 5 estados = {estados[:5]}")
        print(f"U = {valores[:5]}")
        print(f"Observadas: {observadas}; esperada por intervalo: {n / INTERVALOS:g}")
        print(f"Chi²={chi['chi2']:.10g}; gl={chi['gl']}; p={chi['p_chi']:.10g}; {chi['decision_chi']}")
        print(chi["interpretacion_chi"])
        print(f"D+={ks['d_mas']:.10g}; D-={ks['d_menos']:.10g}; D={ks['ks']:.10g}; "
              f"p={ks['p_ks']:.10g}; {ks['decision_ks']}")
        print(ks["interpretacion_ks"])
    guardar_csv(salida / "parametros.csv", metadatos)
    guardar_csv(salida / "pruebas.csv", resumen)
    guardar_csv(salida / "frecuencias.csv", frecuencias)
    resumen_pi, mediciones = medir(parametros)
    guardar_csv(salida / "benchmark.csv", resumen_pi)
    guardar_csv(salida / "mediciones.csv", mediciones)
    print(f"\nResultados Python: {salida}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for nombre, defecto in asdict(Parametros()).items():
        parser.add_argument(f"--{nombre}", type=int, default=defecto)
    parser.add_argument("--n", type=int, default=10000)
    parser.add_argument("--salida", type=Path, default=RAIZ / "resultados/python")
    args = parser.parse_args()
    try:
        if args.n < 50:
            raise ValueError("La ejecución completa requiere N >= 50 para Chi-cuadrado")
        config = Parametros(args.semilla, args.a, args.c, args.m)
        ejecutar(config, args.n, args.salida.resolve())
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
