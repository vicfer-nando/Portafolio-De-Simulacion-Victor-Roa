"""Aplicación de consola de la Práctica 09. Ejecutar: python main.py."""

import argparse
from pathlib import Path

import numpy as np

from simulacion.experimentos import ejecutar_experimentos, exportar_datos
from simulacion.graficas import generar_graficas


def semilla_no_negativa(texto: str) -> int:
    try:
        valor = int(texto)
    except ValueError as error:
        raise argparse.ArgumentTypeError("La semilla debe ser un entero no negativo.") from error
    if valor < 0:
        raise argparse.ArgumentTypeError("La semilla debe ser un entero no negativo.")
    return valor


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Práctica 09: aceptación-rechazo de Von Neumann.")
    parser.add_argument("--semilla", type=semilla_no_negativa, default=42, help="Entero no negativo (predeterminado: 42).")
    parser.add_argument("--mostrar", action="store_true", help="Abre las seis gráficas en ventanas Tk.")
    parser.add_argument("--salida", type=Path, default=Path("resultados"), help="Carpeta de resultados (predeterminada: resultados).")
    args = parser.parse_args(argv)

    print("Práctica N.º 09 | Aceptación-rechazo de Von Neumann")
    print(f"Semilla: {args.semilla} | Generador: PCG64 | N: 1000, 5000, 10000 candidatos")
    print("N cuenta candidatos; cada simulación termina tras evaluar exactamente N pares (X,U).")
    print("Principal: f(x)=2x, g(x)=1, M=2, U<=X, eficiencia teórica=50 %.")
    print("Complementaria: f(x)=3x², g(x)=1, M=3, U<=X², eficiencia teórica=33.33 %.")
    print("Densidades definidas en [0,1] y nulas fuera del soporte.")
    ejecucion = ejecutar_experimentos(args.semilla)
    tablas = exportar_datos(ejecucion, args.salida)
    for etiqueta, archivo, grupo in (
        ("Distribución principal", "resultados_principal.csv", ejecucion.principales),
        ("Distribución complementaria", "resultados_complementaria.csv", ejecucion.complementarias),
    ):
        print(f"\n{etiqueta}")
        print(tablas[archivo].to_string(index=False, float_format=lambda v: f"{v:.4f}"))
        grande = grupo[-1]
        print("Primeros 10 valores aceptados con N=10000:",
              np.array2string(grande.aceptados[:10], precision=6, separator=", "))
    print("\nComparación estadística de las muestras aceptadas (todos los experimentos)")
    estadistica = tablas["comparacion_estadistica.csv"]
    columnas = ["Experimento", "Media experimental", "Media teórica", "Error media (%)",
                "Varianza experimental (ddof=0)", "Varianza teórica", "Error varianza (%)", "KS D", "KS valor p"]
    print(estadistica[columnas].to_string(index=False, float_format=lambda v: f"{v:.6f}", na_rep="No disponible"))
    print("KS D mide la distancia máxima entre la acumulada empírica y la teórica.")
    print("El valor p cuantifica la evidencia frente al modelo bajo la hipótesis nula;")
    print("un valor p alto no demuestra igualdad de distribuciones. No determina el éxito del programa.")
    print("\nExperimento complementario de análisis: influencia de la propuesta (N=10000 cada una)")
    print("Alternativa: g₂(x)=0.5+x, M=4/3; X=(sqrt(1+8V)-1)/2 con V independiente de U.")
    print("Se utiliza R=f(X)/(M*g(X)), con eficiencia teórica del 75 %.")
    print(tablas["comparacion_propuestas.csv"].to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\nInterpretación: E fluctúa alrededor de 100/M. Con más candidatos disminuye")
    print("la incertidumbre típica, sin garantizar mejoras en cada simulación individual.")
    print("La densidad 3x² necesita una envolvente uniforme más alta: M=3, frente a M=2.")
    print("Una propuesta próxima al objetivo permite reducir M y aumentar la aceptación.")
    print("Una mayor aceptación no garantiza menor tiempo si generar candidatos cuesta más.")
    try:
        generar_graficas(ejecucion, args.salida, args.mostrar)
    except (ImportError, RuntimeError) as error:
        parser.exit(1, f"No se pudieron generar o mostrar las gráficas: {error}\n")
    print(f"\nResultados: {args.salida.resolve()}")
    print("Se guardaron 6 PNG, 5 CSV y configuracion.json; muestras_generadas.csv conserva los 52000 candidatos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
