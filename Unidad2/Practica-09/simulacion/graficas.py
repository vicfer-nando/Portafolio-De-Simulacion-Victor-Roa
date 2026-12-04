"""Seis figuras reproducibles; Agg por defecto y ventanas Tk opcionales."""

import os
from pathlib import Path
import sys

import matplotlib
import numpy as np

from .experimentos import Ejecucion

AZUL = "#246B9E"
MORADO = "#7957A3"
VERDE = "#21854A"
ROJO = "#C63D3A"


def configurar_backend(mostrar: bool = False) -> None:
    """Debe llamarse antes de importar pyplot; no requiere escritorio por defecto."""
    if mostrar:
        if sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
            raise RuntimeError("--mostrar requiere una sesión gráfica Linux con pantalla disponible.")
        try:
            matplotlib.use("TkAgg", force=True)
            import tkinter  # noqa: F401; comprobación del backend solicitado
        except ImportError as error:
            raise RuntimeError("--mostrar requiere Tk; instale python3-tk y disponga de una sesión gráfica.") from error
    else:
        matplotlib.use("Agg", force=True)


def generar_graficas(ejecucion: Ejecucion, salida: Path, mostrar: bool = False) -> list[Path]:
    """Usa todos los aceptados en los histogramas y todos los pares en dispersión."""
    configurar_backend(mostrar)
    import matplotlib.pyplot as plt

    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    archivos = []
    figuras = []
    estilo = {
        "font.family": "DejaVu Sans", "font.size": 10,
        "axes.titlesize": 11, "axes.labelsize": 10,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.axisbelow": True, "grid.alpha": 0.18,
        "figure.facecolor": "white", "savefig.facecolor": "white",
        "legend.framealpha": 1.0,
    }

    def guardar(figura, nombre):
        destino = salida / nombre
        figura.savefig(destino, dpi=200)
        archivos.append(destino)
        figuras.append(figura)
        if not mostrar:
            plt.close(figura)

    x = np.linspace(0, 1, 401)
    with plt.rc_context(estilo):
        for grupo, nombre, color in (
            (ejecucion.principales, "principal", AZUL),
            (ejecucion.complementarias, "complementaria", MORADO),
        ):
            objetivo = grupo[0].objetivo
            fig, axes = plt.subplots(1, len(grupo), figsize=(13.5, 4.8), squeeze=False, layout="constrained")
            fig.suptitle(f"Distribución {nombre}: {objetivo.formula} | propuesta uniforme", fontsize=15)
            for ax, r in zip(axes.flat, grupo):
                if r.n_aceptados:
                    ax.hist(r.aceptados, bins=np.linspace(0, 1, 31), density=True,
                            color=color, alpha=0.55, edgecolor="white", linewidth=0.5,
                            label="Densidad de aceptados")
                else:
                    ax.text(0.5, 0.5, "Sin valores aceptados", ha="center", transform=ax.transAxes)
                ax.plot(x, objetivo.densidad(x), color="#202D3A", lw=2.2, label=objetivo.formula)
                ax.set(title=f"N = {r.n:,} | aceptados = {r.n_aceptados:,}".replace(",", " "),
                       xlabel="Valor aceptado X", ylabel="Densidad de probabilidad", xlim=(0, 1))
                ax.grid(True)
                ax.legend(loc="upper left", fontsize=9)
            guardar(fig, f"histograma_distribucion_{nombre}.png")

            fig, axes = plt.subplots(1, len(grupo), figsize=(13.5, 4.9), squeeze=False, layout="constrained")
            fig.suptitle(f"Aceptación y rechazo: {objetivo.formula} | se muestran todos los candidatos", fontsize=14)
            for ax, r in zip(axes.flat, grupo):
                ax.scatter(r.aceptados, r.u_aceptados, color=VERDE, s=4, alpha=0.28,
                           label="Aceptados", edgecolors="none")
                ax.scatter(r.rechazados, r.u_rechazados, color=ROJO, s=4, alpha=0.23,
                           label="Rechazados", edgecolors="none")
                frontera = "U = X" if objetivo.potencia == 1 else "U = X²"
                ax.plot(x, x**objetivo.potencia, color="#202D3A", lw=2, label=frontera)
                ax.set(title=f"N = {r.n} | E = {r.eficiencia:.2f} %", xlabel="Candidato X",
                       ylabel="Número uniforme U", xlim=(0, 1), ylim=(0, 1))
                ax.set_aspect("equal")
                ax.grid(True)
                ax.legend(loc="upper left", fontsize=9, markerscale=3)
            guardar(fig, f"aceptados_rechazados_{nombre}.png")

        fig, ax = plt.subplots(figsize=(10, 5.6), layout="constrained")
        for grupo, color in ((ejecucion.principales, AZUL), (ejecucion.complementarias, MORADO)):
            teorica = grupo[0].eficiencia_teorica
            ax.plot([str(r.n) for r in grupo], [r.eficiencia for r in grupo],
                    "o-", color=color, lw=2, label=f"{grupo[0].objetivo.formula}: experimental")
            ax.axhline(teorica, color=color, linestyle="--", alpha=0.8,
                       label=f"{grupo[0].objetivo.formula}: teórica ({teorica:.2f} %)")
            for i, r in enumerate(grupo):
                ax.annotate(f"{r.eficiencia:.2f} %", (i, r.eficiencia), xytext=(0, 9),
                            textcoords="offset points", ha="center", color=color)
        ax.set(title="Eficiencias de las simulaciones con propuesta uniforme",
               xlabel="Número total de candidatos N (escala categórica)", ylabel="Eficiencia (%)", ylim=(25, 60))
        ax.grid(True)
        ax.legend(loc="center right", fontsize=9)
        guardar(fig, "comparacion_eficiencias.png")

        fig, (ax, densidades) = plt.subplots(1, 2, figsize=(13.5, 5.6), layout="constrained")
        fig.suptitle("Experimento complementario: influencia de la propuesta | objetivo f(x) = 2x", fontsize=14)
        posiciones = np.arange(2)
        experimental = [r.eficiencia for r in ejecucion.propuestas]
        teorica = [r.eficiencia_teorica for r in ejecucion.propuestas]
        barras_e = ax.bar(posiciones - 0.18, experimental, width=0.36, color=AZUL, label="Experimental")
        barras_t = ax.bar(posiciones + 0.18, teorica, width=0.36, color="#A7B8C5", label="Teórica")
        ax.bar_label(barras_e, fmt="%.2f %%", padding=4, fontsize=9)
        ax.bar_label(barras_t, fmt="%.2f %%", padding=4, fontsize=9)
        ax.set_xticks(posiciones, ["Uniforme\ng₁(x) = 1", "Alternativa\ng₂(x) = 0.5 + x"])
        ax.set(ylabel="Eficiencia (%)", ylim=(0, 95),
               title=f"{ejecucion.propuestas[0].n} candidatos por propuesta")
        ax.grid(axis="y")
        ax.legend(loc="upper left")
        densidades.plot(x, ejecucion.propuestas[0].objetivo.densidad(x), color="#202D3A", lw=2.7, label="Objetivo f(x) = 2x")
        for r, color, indice in zip(ejecucion.propuestas, (AZUL, MORADO), ("₁", "₂")):
            gx = r.propuesta.densidad(x)
            densidades.plot(x, gx, color=color, lw=1.8, label=f"Densidad g{indice}(x)")
            densidades.plot(x, r.m * gx, color=color, lw=2, linestyle="--",
                            label=f"Envolvente M{indice}g{indice}(x), M{indice}={r.m:.3g}")
        densidades.set(title="Densidades y envolventes", xlabel="x", ylabel="Densidad / envolvente", xlim=(0, 1), ylim=(0, 2.25))
        densidades.grid(True)
        densidades.legend(loc="upper left", fontsize=9)
        guardar(fig, "comparacion_propuestas.png")

    if mostrar:
        plt.show()
        for figura in figuras:
            plt.close(figura)
    return archivos
