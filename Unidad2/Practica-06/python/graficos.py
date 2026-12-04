"""Gráfica de la ECDF como función escalonada, incluidos los valores repetidos."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def guardar_ecdf(datos, configuracion, destino):
    valores, cantidades = np.unique(np.sort(datos), return_counts=True)
    acumulada = np.cumsum(cantidades) / len(datos)
    x = np.r_[0.0, valores, 1.0]
    y = np.r_[0.0, acumulada, 1.0]
    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
    ax.step(x, y, where="post", label="Distribución empírica", linewidth=1.6)
    ax.plot([0, 1], [0, 1], "--", label="Uniforme teórica: F(x) = x", color="#b34b29")
    ax.set(title=f"LCG {configuracion}: distribución acumulada (N = {len(datos):,})",
           xlabel="Valor normalizado u", ylabel="Probabilidad acumulada",
           xlim=(0, 1), ylim=(-0.02, 1.02))
    ax.grid(alpha=0.25)
    ax.legend(loc="lower right")
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, dpi=180)
    plt.close(fig)
