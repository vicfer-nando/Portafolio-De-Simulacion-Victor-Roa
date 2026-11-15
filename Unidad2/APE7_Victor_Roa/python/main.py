"""Ejecuta calentamiento, repeticiones y exportaciones de Python."""

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import sys

import matplotlib
import numpy as np
import pandas as pd

from generador import A, C, M, primeros_valores, validar_semilla
from monte_carlo import TAMANOS, simular

RAIZ = Path(__file__).resolve().parents[1]


def nombre_procesador():
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as clave:
                return winreg.QueryValueEx(clave, "ProcessorNameString")[0].strip()
        except OSError:
            pass
    return platform.processor() or os.environ.get("PROCESSOR_IDENTIFIER", "No disponible")


def ejecutar(semilla=42, repeticiones=5, calentamientos=5, salida=RAIZ / "resultados"):
    validar_semilla(semilla)
    if repeticiones < 5 or calentamientos < 5:
        raise ValueError("Se requieren al menos 5 repeticiones y 5 calentamientos.")
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    print(f"Python {platform.python_version()}: {calentamientos} calentamientos de N={max(TAMANOS)}")
    for _ in range(calentamientos):
        simular(max(TAMANOS), semilla)
    mediciones, resumen = [], []
    for n in TAMANOS:
        resultados = [simular(n, semilla) for _ in range(repeticiones)]
        if len({r.dentro for r in resultados}) != 1:
            raise RuntimeError("Se perdió la reproducibilidad entre repeticiones.")
        for repeticion, r in enumerate(resultados, 1):
            mediciones.append(dict(repeticion=repeticion, **asdict(r)))
        tiempos = np.array([r.tiempo_ms for r in resultados])
        fila = asdict(resultados[0])
        fila.pop("tiempo_ms")
        fila.update(a=A, c=C, m=M, repeticiones=repeticiones,
                    calentamientos=calentamientos,
                    tiempo_promedio_ms=float(np.mean(tiempos)),
                    tiempo_mediana_ms=float(np.median(tiempos)),
                    desviacion_ms=float(np.std(tiempos, ddof=1)))
        resumen.append(fila)
    tabla = pd.DataFrame(resumen)
    tabla.to_csv(salida / "resultados_python.csv", index=False, float_format="%.17g")
    pd.DataFrame(mediciones).to_csv(salida / "mediciones_python.csv", index=False, float_format="%.17g")
    pd.DataFrame(primeros_valores(semilla)).to_csv(salida / "secuencia_python.csv", index=False, float_format="%.17g")
    entorno = dict(fecha_utc=datetime.now(timezone.utc).isoformat(),
                   python=sys.version, ejecutable=sys.executable,
                   sistema=platform.platform(), arquitectura=platform.machine(),
                   procesador=nombre_procesador(),
                   procesadores_logicos=os.cpu_count(),
                   numpy=np.__version__, pandas=pd.__version__, matplotlib=matplotlib.__version__,
                   semilla=semilla, a=A, c=C, m=M, calentamientos=calentamientos,
                   repeticiones=repeticiones,
                   metodologia="Bucle escalar; calentamiento de N=1000000 antes de las mediciones; tiempos internos sin E/S.")
    (salida / "entorno_python.json").write_text(json.dumps(entorno, indent=2, ensure_ascii=False), encoding="utf-8")
    print(tabla[["n", "semilla", "dentro", "fuera", "pi_estimado", "error_absoluto",
                 "tiempo_promedio_ms", "tiempo_mediana_ms"]].to_string(index=False))
    print("Exportación Python correcta.")
    return tabla


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semilla", type=int, default=42)
    parser.add_argument("--repeticiones", type=int, default=5)
    parser.add_argument("--calentamientos", type=int, default=5)
    parser.add_argument("--salida", type=Path, default=RAIZ / "resultados")
    args = parser.parse_args()
    try:
        ejecutar(args.semilla, args.repeticiones, args.calentamientos, args.salida)
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
