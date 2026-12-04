"""Gráficas académicas con densidades normalizadas y escalas comparables.

pyplot se importa después de que main seleccione el backend. Así, importar
este módulo no abre ventanas ni impide utilizar un backend no interactivo.
"""

from pathlib import Path

import numpy as np

COLORES = ("#246A9A", "#C26B21", "#278568")
ESTILO = {
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.labelsize": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
}


def _preparar_eje(eje, titulo: str, etiqueta_x: str) -> None:
    eje.set(title=titulo, xlabel=etiqueta_x, ylabel="Densidad de probabilidad")
    eje.grid(axis="y", alpha=0.22, linewidth=0.7)
    eje.set_axisbelow(True)


def _guardar(figura, ruta: Path, mostrar: bool) -> Path:
    from matplotlib import pyplot as plt

    ruta.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(ruta, dpi=200, bbox_inches="tight")
    if not mostrar:
        plt.close(figura)
    return ruta


def graficar_uniforme(
    uniformes: np.ndarray, carpeta: Path, mostrar: bool = False,
) -> Path:
    """Guarda el histograma uniforme junto a su densidad teórica constante."""
    from matplotlib import pyplot as plt

    with plt.rc_context(ESTILO):
        figura, eje = plt.subplots(figsize=(9, 5), layout="constrained")
        eje.hist(uniformes, bins=np.linspace(0, 1, 41), density=True,
                 color=COLORES[0], alpha=0.65, edgecolor="white",
                 label=f"Muestra uniforme (N={len(uniformes):,})")
        eje.plot([0, 1], [1, 1], color="#9B3838", linewidth=2,
                 label="Densidad teórica: f(u) = 1")
        _preparar_eje(eje, "Distribución uniforme U(0, 1)", "Valor uniforme u (adimensional)")
        eje.set_xlim(0, 1)
        eje.legend(loc="upper right")
        return _guardar(figura, carpeta / "histograma_uniforme.png", mostrar)


def graficar_exponencial(
    muestra: np.ndarray, tasa: float, carpeta: Path, mostrar: bool = False,
) -> Path:
    """Guarda el histograma exponencial con f(x)=lambda*exp(-lambda*x)."""
    from matplotlib import pyplot as plt

    with plt.rc_context(ESTILO):
        figura, eje = plt.subplots(figsize=(9, 5), layout="constrained")
        limite = float(np.max(muestra)) * 1.03
        eje.hist(muestra, bins=np.linspace(0, limite, 61), density=True,
                 color=COLORES[0], alpha=0.60, edgecolor="white",
                 label=f"Transformada Inversa (N={len(muestra):,})")
        x = np.linspace(0, limite, 800)
        eje.plot(x, tasa * np.exp(-tasa * x), color="#9B3838", linewidth=2.2,
                 label=rf"Densidad teórica: $\lambda e^{{-\lambda x}}$, λ={tasa:g}")
        _preparar_eje(eje, f"Distribución exponencial mediante Transformada Inversa (λ={tasa:g})",
                      "Tiempo de espera x (unidades de tiempo)")
        eje.set_xlim(0, limite)
        eje.legend()
        return _guardar(figura, carpeta / "histograma_exponencial.png", mostrar)


def graficar_comparacion(
    muestras: dict[float, np.ndarray], carpeta: Path, mostrar: bool = False,
) -> Path:
    """Compara las tasas con los mismos 80 intervalos y la muestra completa.

    El segundo panel amplía el inicio sin recalcular ni renormalizar los
    histogramas. La cola permanece incluida en el panel de rango completo.
    """
    from matplotlib import pyplot as plt

    with plt.rc_context(ESTILO):
        figura, ejes = plt.subplots(1, 2, figsize=(13, 5), sharey=True,
                                   layout="constrained")
        limite = max(float(np.max(x)) for x in muestras.values()) * 1.03
        bordes = np.linspace(0, limite, 81)
        x = np.linspace(0, limite, 1000)
        for (tasa, muestra), color in zip(muestras.items(), COLORES):
            for eje in ejes:
                eje.hist(muestra, bins=bordes, density=True, alpha=0.28,
                         color=color, edgecolor=color, linewidth=0.6,
                         label=f"Muestra λ={tasa:g}")
                eje.plot(x, tasa * np.exp(-tasa * x), color=color,
                         linewidth=1.8, label=f"Teórica λ={tasa:g}")
        for eje, titulo in zip(ejes, ("Rango completo", "Detalle de tiempos cortos")):
            _preparar_eje(eje, titulo, "Tiempo de espera x (unidades de tiempo)")
        ejes[0].set_xlim(0, limite)
        ejes[1].set_xlim(0, min(6.0, limite))
        ejes[1].set_ylabel("")
        ejes[0].legend(fontsize=9)
        figura.suptitle("Efecto de λ sobre la distribución exponencial · misma muestra uniforme",
                         fontsize=15)
        return _guardar(figura, carpeta / "comparacion_lambda.png", mostrar)
