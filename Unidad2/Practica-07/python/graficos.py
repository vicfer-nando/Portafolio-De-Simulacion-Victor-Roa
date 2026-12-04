"""Gráficos derivados del CSV consolidado y de puntos del mismo LCG."""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from generador import Generador

RAIZ = Path(__file__).resolve().parents[1]


def generar(carpeta=RAIZ / "resultados"):
    carpeta = Path(carpeta)
    tabla = pd.read_csv(carpeta / "comparacion_resultados.csv", float_precision="round_trip")
    destino = carpeta / "graficos"
    destino.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.dpi": 120, "savefig.dpi": 200})

    def guardar(fig, nombre):
        fig.tight_layout()
        fig.savefig(destino / nombre, facecolor="white")
        plt.close(fig)

    n = 10_000
    semilla = int(tabla.semilla.iloc[0])
    g = Generador(semilla)
    puntos = np.array([(g.uniforme(), g.uniforme()) for _ in range(n)])
    dentro = np.sum(puntos * puntos, axis=1) <= 1.0
    pi = 4 * np.count_nonzero(dentro) / n
    fig, ax = plt.subplots(figsize=(7.2, 7.2))
    for seleccion, color, etiqueta in ((dentro, "#146a87", "Dentro"), (~dentro, "#dd6b35", "Fuera")):
        ax.scatter(*puntos[seleccion].T, s=5, alpha=0.48, c=color, label=f"{etiqueta}: {np.count_nonzero(seleccion):,}", rasterized=True)
    x = np.linspace(0, 1, 500)
    ax.plot(x, np.sqrt(1 - x * x), color="#172b4d", linewidth=2, label="x² + y² = 1")
    ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Coordenada x", ylabel="Coordenada y",
           title=f"Estimación de π mediante Monte Carlo\nN = {n:,} · semilla = {semilla} · π estimado = {pi:.6f}")
    ax.set_aspect("equal", adjustable="box")
    ax.legend(loc="lower left", framealpha=0.95, markerscale=2)
    guardar(fig, "simulacion_monte_carlo.png")

    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.plot(tabla.N, tabla.pi_estimado, "o-", color="#146a87", label="Python = Java (validado)")
    ax.axhline(np.pi, color="#dd6b35", linestyle="--", label=f"π real = {np.pi:.8f}")
    for indice, fila in enumerate(tabla.itertuples()):
        alineacion = "left" if indice == 0 else "right" if indice == len(tabla) - 1 else "center"
        desplazamiento = (0, -18) if indice == 0 else (0, 9)
        ax.annotate(f"{fila.pi_estimado:.6f}", (fila.N, fila.pi_estimado), xytext=desplazamiento, textcoords="offset points", ha=alineacion)
    ax.set(xscale="log", xlabel="Tamaño de muestra N (escala logarítmica)", ylabel="Estimación de π", title="Convergencia observada con la misma semilla")
    ax.margins(y=0.25)
    ax.grid(alpha=0.2)
    ax.legend()
    guardar(fig, "convergencia_pi.png")

    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.plot(tabla.N, tabla.error_absoluto, "o-", color="#146a87", label="Error absoluto observado")
    # Referencia de pendiente; no es una predicción del error de una trayectoria.
    referencia = tabla.error_absoluto.iloc[0] * np.sqrt(tabla.N.iloc[0] / tabla.N)
    ax.plot(tabla.N, referencia, "--", color="#dd6b35", label="Pendiente N⁻¹ᐟ² anclada al primer error")
    ax.set(xscale="log", xlabel="Tamaño de muestra N (escala logarítmica)", ylabel="|π − π estimado|", title="Error absoluto: trayectoria con semilla fija")
    if (tabla.error_absoluto > 0).all():
        ax.set_yscale("log")
    ax.grid(alpha=0.2, which="both")
    ax.legend()
    guardar(fig, "error_absoluto.png")

    fig, ax = plt.subplots(figsize=(9, 5.4))
    for columna, color, etiqueta in (("tiempo_python_ms", "#146a87", "Python"), ("tiempo_java_ms", "#dd6b35", "Java")):
        ax.plot(tabla.N, tabla[columna], "o-", color=color, label=etiqueta)
    ax.set(xscale="log", yscale="log", xlabel="Tamaño de muestra N (escala logarítmica)",
           ylabel="Tiempo promedio (ms, escala logarítmica)", title="Tiempo del núcleo de Monte Carlo después del calentamiento")
    ax.grid(alpha=0.2, which="both")
    ax.legend()
    guardar(fig, "comparacion_tiempos.png")
    print(f"Cuatro gráficos generados en {destino}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resultados", type=Path, default=RAIZ / "resultados")
    generar(parser.parse_args().resultados)
