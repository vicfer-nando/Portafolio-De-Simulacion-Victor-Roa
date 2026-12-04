"""Diseño reproducible de experimentos y exportación de sus resultados."""

from dataclasses import dataclass
from importlib.metadata import version
import json
from numbers import Integral
from pathlib import Path
import platform

import numpy as np
import pandas as pd

from .aceptacion_rechazo import Resultado, simular, validar_n
from .distribuciones import PRINCIPAL, COMPLEMENTARIA, UNIFORME, ALTERNATIVA
from .estadisticas import resumir_estadisticas

TAMANOS = (1000, 5000, 10000)
ARCHIVOS_CSV = (
    "resultados_principal.csv", "resultados_complementaria.csv",
    "comparacion_propuestas.csv", "comparacion_estadistica.csv", "muestras_generadas.csv",
)
ARCHIVOS_PNG = (
    "histograma_distribucion_principal.png", "aceptados_rechazados_principal.png",
    "histograma_distribucion_complementaria.png", "aceptados_rechazados_complementaria.png",
    "comparacion_eficiencias.png", "comparacion_propuestas.png",
)
ARCHIVOS_ESPERADOS = (*ARCHIVOS_CSV, *ARCHIVOS_PNG, "configuracion.json")


@dataclass
class Ejecucion:
    """Separa los experimentos principales del análisis de propuestas."""

    principales: list[Resultado]
    complementarias: list[Resultado]
    propuestas: list[Resultado]
    configuracion: dict

    @property
    def todos(self) -> list[Resultado]:
        return self.principales + self.complementarias + self.propuestas


def ejecutar_experimentos(
    semilla: int = 42,
    tamanos: tuple[int, ...] = TAMANOS,
    n_propuestas: int = 10000,
) -> Ejecucion:
    """Asigna una secuencia hija a cada experimento y dos nietas para X y U.

    PCG64 se selecciona explícitamente. No se reinicia la misma semilla
    entre experimentos. El orden y las claves de los flujos quedan registrados.
    """
    if isinstance(semilla, bool) or not isinstance(semilla, Integral) or semilla < 0:
        raise ValueError("La semilla debe ser un entero no negativo.")
    tamanos = tuple(validar_n(n) for n in tamanos)
    if not tamanos or len(set(tamanos)) != len(tamanos):
        raise ValueError("Indique tamaños positivos distintos y al menos uno.")
    n_propuestas = validar_n(n_propuestas)
    planes = [
        (f"{objetivo.identificador}_n{n}", objetivo, UNIFORME, m, n)
        for objetivo, m in ((PRINCIPAL, 2.0), (COMPLEMENTARIA, 3.0))
        for n in tamanos
    ]
    planes += [
        (f"propuestas_{propuesta.identificador}_n{n_propuestas}", PRINCIPAL, propuesta, m, n_propuestas)
        for propuesta, m in ((UNIFORME, 2.0), (ALTERNATIVA, 4 / 3))
    ]
    raiz = np.random.SeedSequence(int(semilla))
    resultados = []
    registros = []
    for plan, secuencia in zip(planes, raiz.spawn(len(planes))):
        identificador, objetivo, propuesta, m, n = plan
        secuencia_x, secuencia_u = secuencia.spawn(2)
        rng_x = np.random.Generator(np.random.PCG64(secuencia_x))
        rng_u = np.random.Generator(np.random.PCG64(secuencia_u))
        resultados.append(simular(n, objetivo, propuesta, m, rng_x, rng_u, identificador))
        registros.append({
            "experimento": identificador,
            "objetivo": objetivo.formula,
            "propuesta": propuesta.formula,
            "numero_candidatos": n,
            "M": m,
            "eficiencia_teorica_porcentaje": 100 / m,
            "clave_experimento": list(secuencia.spawn_key),
            "clave_X": list(secuencia_x.spawn_key),
            "clave_U": list(secuencia_u.spawn_key),
        })
    configuracion = {
        "semilla": int(semilla),
        "tamanos_principales": list(tamanos),
        "candidatos_por_propuesta": n_propuestas,
        "soporte": [0, 1],
        "generador": "PCG64",
        "esquema": "SeedSequence(semilla).spawn(experimentos); cada hijo.spawn(2) para X y U",
        "criterio": "U <= f(X)/(M*g(X))",
        "inversa_propuesta_alternativa": "(sqrt(1+8*V)-1)/2",
        "ddof_varianza": 0,
        "prueba_ks": "bilateral, CDF teórica conocida, scipy.stats.kstest(method='auto')",
        "graficas": {"dpi": 200, "intervalos_histograma": 30, "dispersion": "todos los candidatos"},
        "versiones": {"python": platform.python_version(), **{
            paquete: version(paquete) for paquete in ("numpy", "matplotlib", "scipy", "pandas")
        }},
        "experimentos": registros,
    }
    corte = len(tamanos)
    return Ejecucion(resultados[:corte], resultados[corte:2*corte], resultados[2*corte:], configuracion)


def tabla_eficiencias(resultados: list[Resultado]) -> pd.DataFrame:
    """Los valores se calculan con todos los candidatos, sin redondeo previo."""
    filas = []
    for r in resultados:
        if r.n_aceptados + r.n_rechazados != r.n:
            raise RuntimeError("Contadores inconsistentes.")
        filas.append({
            "Número de candidatos": r.n,
            "Aceptados": r.n_aceptados,
            "Rechazados": r.n_rechazados,
            "Eficiencia experimental (%)": r.eficiencia,
            "Eficiencia teórica (%)": r.eficiencia_teorica,
            "Diferencia absoluta (puntos porcentuales)": abs(r.eficiencia - r.eficiencia_teorica),
        })
    return pd.DataFrame(filas)


def construir_tablas(ejecucion: Ejecucion) -> dict[str, pd.DataFrame]:
    comparacion = tabla_eficiencias(ejecucion.propuestas)
    comparacion.insert(0, "Distribución propuesta", [r.propuesta.formula for r in ejecucion.propuestas])
    comparacion.insert(1, "M", [r.m for r in ejecucion.propuestas])
    return {
        "resultados_principal.csv": tabla_eficiencias(ejecucion.principales),
        "resultados_complementaria.csv": tabla_eficiencias(ejecucion.complementarias),
        "comparacion_propuestas.csv": comparacion,
        "comparacion_estadistica.csv": pd.DataFrame([resumir_estadisticas(r) for r in ejecucion.todos]),
    }


def exportar_datos(ejecucion: Ejecucion, salida: Path) -> dict[str, pd.DataFrame]:
    """Guarda CSV UTF-8 con precisión de ida y vuelta para auditar decisiones."""
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    tablas = construir_tablas(ejecucion)
    for nombre, tabla in tablas.items():
        tabla.to_csv(salida / nombre, index=False, encoding="utf-8", float_format="%.17g")
    muestras = pd.concat([
        pd.DataFrame({
            "experimento": r.identificador,
            "distribucion_objetivo": r.objetivo.formula,
            "distribucion_propuesta": r.propuesta.formula,
            "numero_candidatos": r.n,
            "numero_candidato": np.arange(1, r.n + 1),
            "X": r.x,
            "U": r.u,
            "razon_aceptacion": r.razon,
            "estado": np.where(r.aceptado, "aceptado", "rechazado"),
        }) for r in ejecucion.todos
    ], ignore_index=True)
    muestras.to_csv(salida / "muestras_generadas.csv", index=False, encoding="utf-8", float_format="%.17g")
    (salida / "configuracion.json").write_text(
        json.dumps(ejecucion.configuracion, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return tablas
