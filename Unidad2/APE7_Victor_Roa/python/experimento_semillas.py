"""Comprobación complementaria; no reemplaza los tamaños de la guía."""

import argparse
from pathlib import Path
import pandas as pd
from monte_carlo import simular

RAIZ = Path(__file__).resolve().parents[1]


def ejecutar(carpeta=RAIZ / "resultados"):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    filas = []
    for semilla in (0, 1, 2, 3, 4, 5, 7, 42, 123, 2026):
        anterior = None
        for n in (1000, 10000, 100000):
            r = simular(n, semilla)
            filas.append(dict(semilla=semilla, n=n, dentro=r.dentro, pi_estimado=r.pi_estimado,
                              error_absoluto=r.error_absoluto,
                              aumento_error=False if anterior is None else r.error_absoluto > anterior))
            anterior = r.error_absoluto
    tabla = pd.DataFrame(filas)
    tabla.to_csv(carpeta / "experimento_semillas.csv", index=False, float_format="%.17g")
    resumen = tabla.groupby("n").agg(error_medio=("error_absoluto", "mean"),
                                     error_mediano=("error_absoluto", "median"),
                                     aumentos_error=("aumento_error", "sum"))
    resumen.to_csv(carpeta / "resumen_semillas.csv", float_format="%.17g")
    texto = ("EXPERIMENTO COMPLEMENTARIO: 10 semillas, N=1000,10000,100000.\n"
             "Cada tamaño reinicia el LCG. Las semillas son trayectorias distintas del mismo LCG;\n"
             "no constituyen una prueba de independencia ni una certificación estadística.\n"
             f"Transiciones con aumento del error: {int(tabla.aumento_error.sum())} de 20.\n"
             f"Semillas con al menos un aumento: {sorted(set(tabla.loc[tabla.aumento_error, 'semilla'].tolist()))}.\n\n"
             + resumen.to_string() + "\n")
    (carpeta / "experimento_semillas.txt").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resultados", type=Path, default=RAIZ / "resultados")
    ejecutar(parser.parse_args().resultados)
