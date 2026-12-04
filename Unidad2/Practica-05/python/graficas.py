"""Gráficas reproducibles con backend sin escritorio gráfico."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

AZUL, NARANJA = "#176B99", "#D46628"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 110})


def guardar(fig, destino):
    fig.tight_layout()
    fig.savefig(destino, dpi=180, facecolor="white")
    plt.close(fig)


def graficar_secuencia(valores, semilla, salida):
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    k = min(200, len(valores))
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.plot(range(1, k + 1), valores[:k], color=AZUL, linewidth=1, marker=".", markersize=3)
    ax.set(xlabel="Número de observación", ylabel="Valor normalizado U(n)", ylim=(0, 1),
           title=f"Secuencia LCG · semilla {semilla}\nPrimeras {k} de {len(valores)} observaciones")
    ax.grid(alpha=.18)
    guardar(fig, salida / "secuencia.png")

    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.hist(valores, bins=np.linspace(0, 1, 21), density=True,
            color=AZUL, edgecolor="white", alpha=.85, label="Densidad experimental (20 intervalos)")
    ax.axhline(1, color=NARANJA, linestyle="--", label="Referencia uniforme: f(u) = 1")
    ax.set(xlabel="Valor normalizado U(n)", ylabel="Densidad de probabilidad", xlim=(0, 1),
           title=f"Histograma LCG · semilla {semilla} · N = {len(valores)}")
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.14), frameon=False, ncol=1)
    guardar(fig, salida / "histograma.png")

    fig, ax = plt.subplots(figsize=(8, 6.5))
    ax.scatter(valores[:-1], valores[1:], s=3, alpha=.35, color=AZUL, rasterized=True)
    ax.set(xlabel="U(n)", ylabel="U(n+1)", xlim=(0, 1), ylim=(0, 1),
           title=f"Pares consecutivos · semilla {semilla} · {len(valores)-1} pares")
    fig.text(.5, .015, "La apariencia uniforme no demuestra independencia estadística.",
             ha="center", fontsize=9)
    fig.tight_layout(rect=(0, .04, 1, 1))
    fig.savefig(salida / "dispersion.png", dpi=180)
    plt.close(fig)


def comparar_semillas(experimentos, salida):
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for (semilla, valores), color in zip(experimentos.items(), [AZUL, NARANJA]):
        k = min(80, len(valores))
        ax.plot(range(1, k + 1), valores[:k], color=color, linewidth=1, alpha=.8,
                label=f"Semilla {semilla}")
    ax.set(xlabel="Número de observación", ylabel="U(n)", ylim=(0, 1),
           title=f"Comparación de semillas · primeras {k} observaciones")
    ax.legend(frameon=False)
    ax.grid(alpha=.18)
    guardar(fig, Path(salida) / "comparacion_semillas.png")
