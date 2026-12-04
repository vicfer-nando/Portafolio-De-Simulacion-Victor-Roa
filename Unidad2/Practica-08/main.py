"""Aplicación de consola de la Práctica N.º 08 de Simulación."""

import argparse
import json
import os
from pathlib import Path
import platform

import matplotlib
import numpy as np
import pandas as pd

from simulacion.distribuciones import (
    N_PREDETERMINADO,
    SEMILLA_PREDETERMINADA,
    TASAS,
    generar_uniformes,
    transformar_exponencial,
)
from simulacion.estadisticas import comparar_exponenciales, comparar_uniforme
from simulacion.graficas import (
    graficar_comparacion,
    graficar_exponencial,
    graficar_uniforme,
)


def entero_positivo(texto: str) -> int:
    """Valida el tamaño de muestra recibido en la línea de comandos."""
    valor = int(texto)
    if valor <= 0:
        raise argparse.ArgumentTypeError("Debe ser un entero mayor que cero.")
    return valor


def semilla_no_negativa(texto: str) -> int:
    """Valida una semilla entera no negativa."""
    valor = int(texto)
    if valor < 0:
        raise argparse.ArgumentTypeError("La semilla no puede ser negativa.")
    return valor


def crear_argumentos() -> argparse.ArgumentParser:
    """Configura una ejecución automática con opciones de reproducibilidad."""
    parser = argparse.ArgumentParser(
        description="Práctica 08: generación de variables mediante Transformada Inversa.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--semilla", type=semilla_no_negativa,
                        default=SEMILLA_PREDETERMINADA, help="Semilla del generador PCG64.")
    parser.add_argument("--n", type=entero_positivo, default=N_PREDETERMINADO,
                        help="Cantidad de uniformes y de exponenciales por tasa.")
    parser.add_argument("--salida", type=Path, default=Path("resultados"),
                        help="Carpeta de resultados, relativa al directorio de ejecución.")
    parser.add_argument("--mostrar", action="store_true",
                        help="Abre ventanas al terminar; requiere escritorio y Tk.")
    return parser


def configurar_backend(mostrar: bool) -> None:
    """Utiliza Agg por defecto y TkAgg cuando se solicitan ventanas."""
    if not mostrar:
        matplotlib.use("Agg", force=True)
        return
    if platform.system() == "Linux" and not (
        os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
    ):
        raise RuntimeError("--mostrar requiere una sesión gráfica. Ejecute sin --mostrar en servidores.")
    try:
        import tkinter
    except ImportError as exc:
        raise RuntimeError("La visualización requiere instalar python3-tk.") from exc
    try:
        matplotlib.use("TkAgg", force=True)
        from matplotlib import pyplot as plt

        figura = plt.figure()
        plt.close(figura)
    except (ImportError, RuntimeError, tkinter.TclError) as exc:
        raise RuntimeError(
            "No fue posible abrir ventanas. Compruebe python3-tk y el acceso al escritorio; "
            "también puede ejecutar sin --mostrar."
        ) from exc


def ejecutar_simulacion(n: int, semilla: int, carpeta: Path, mostrar: bool = False) -> None:
    """Ejecuta las cinco actividades, guarda datos reales y presenta resultados."""
    configurar_backend(mostrar)
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    formato = lambda valor: f"{valor:.6f}"

    print("Práctica N.º 08 · Simulación")
    print("Generación de variables aleatorias mediante el método de Transformada Inversa")
    print(f"\nConfiguración: N={n:,}; semilla={semilla}; generador=PCG64; tasas={TASAS}")
    print("Varianza poblacional: ddof=0 (divisor N para describir toda la muestra simulada).")

    uniformes = generar_uniformes(n, semilla)
    tabla_uniforme = comparar_uniforme(uniformes)
    print("\nActividad 1 · Distribución uniforme U(0,1)")
    print(f"Intervalo verificado: 0 < U < 1; datos: {len(uniformes):,}.")
    print(tabla_uniforme.to_string(index=False, float_format=formato))
    graficar_uniforme(uniformes, carpeta, mostrar)

    inicial = transformar_exponencial(uniformes, TASAS[0])
    print("\nActividad 2 · Transformada Inversa: X = -ln(1-U)/λ; λ=0.5")
    print(f"Primeros {min(10, n)} valores exponenciales:")
    print(np.array2string(inicial[:10], precision=6, separator=", "))
    print(f"Total generado: {len(inicial):,}. Todos los valores son finitos y no negativos.")

    print("\nActividad 3 · Histograma normalizado y densidad teórica exponencial")
    graficar_exponencial(inicial, TASAS[0], carpeta, mostrar)
    print("Histograma y curva f(x)=λ·exp(-λx) guardados.")

    print("\nActividad 4 · Comparación de momentos para λ=0.5")
    tabla_inicial = comparar_exponenciales({TASAS[0]: inicial})
    print(tabla_inicial.to_string(index=False, float_format=formato))

    print("\nActividad 5 · Comparación de λ=0.5, λ=1.0 y λ=2.0")
    muestras = {TASAS[0]: inicial}
    for tasa in TASAS[1:]:
        muestras[tasa] = transformar_exponencial(uniformes, tasa)
    tabla = comparar_exponenciales(muestras)
    print("Se reutilizan los mismos uniformes para las tres tasas.")
    print(tabla.to_string(index=False, float_format=formato))
    graficar_comparacion(muestras, carpeta, mostrar)

    datos = pd.DataFrame({"uniforme": uniformes})
    for tasa, muestra in muestras.items():
        datos[f"exponencial_lambda_{tasa:.1f}"] = muestra
    datos.to_csv(carpeta / "muestras_generadas.csv", index=False, encoding="utf-8")
    tabla.to_csv(carpeta / "comparacion_estadistica.csv", index=False, encoding="utf-8")
    configuracion = {
        "n": n,
        "semilla": semilla,
        "generador": "PCG64",
        "tasas": list(TASAS),
        "ddof": 0,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "matplotlib": matplotlib.__version__,
        "backend": matplotlib.get_backend(),
    }
    (carpeta / "configuracion.json").write_text(
        json.dumps(configuracion, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
    )

    error_media = float(tabla.iloc[0]["Error porcentual de la media (%)"])
    error_varianza = float(tabla.iloc[0]["Error porcentual de la varianza (%)"])
    print("\nInterpretación")
    print(f"Errores observados: media={error_media:.4f} %; varianza={error_varianza:.4f} %.")
    print("Al aumentar λ, la media disminuye como 1/λ y la varianza como 1/λ².")
    print("Las diferencias con la teoría reflejan la variabilidad de una muestra finita.")
    print("Como Xλ = X1/λ, los errores porcentuales son iguales para las tres tasas.")
    print("Las tres muestras están relacionadas; no son experimentos independientes.")
    print(f"\nArchivos generados en: {carpeta}")
    for nombre in (
        "histograma_uniforme.png", "histograma_exponencial.png", "comparacion_lambda.png",
        "comparacion_estadistica.csv", "muestras_generadas.csv", "configuracion.json",
    ):
        print(f"  {carpeta / nombre}")
    if mostrar:
        from matplotlib import pyplot as plt

        plt.show()
        plt.close("all")


def main() -> None:
    """Punto de entrada de la aplicación de consola."""
    parser = crear_argumentos()
    argumentos = parser.parse_args()
    try:
        ejecutar_simulacion(argumentos.n, argumentos.semilla, argumentos.salida, argumentos.mostrar)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
