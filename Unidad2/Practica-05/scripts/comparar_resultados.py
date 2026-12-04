"""Compara CSV auténticos; devuelve un código distinto de cero ante discrepancias."""

import argparse
import csv
import math
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "python"))
from graficas import plt, guardar, AZUL, NARANJA
from estadisticas import calcular


def leer(ruta, columnas=None):
    with Path(ruta).open(encoding="utf-8", newline="") as archivo:
        lector = csv.DictReader(archivo)
        if columnas is not None and lector.fieldnames != columnas:
            raise ValueError(f"Cabecera inválida en {Path(ruta).name}")
        filas = list(lector)
        if not filas or any(None in f or any(v is None for v in f.values()) for f in filas):
            raise ValueError(f"CSV vacío o irregular: {Path(ruta).name}")
        return filas


def configuraciones(carpeta):
    filas = leer(carpeta / "configuracion.csv", ["a", "c", "m", "semilla", "observaciones"])
    datos = {int(f["semilla"]): {k: int(v) for k, v in f.items()} for f in filas}
    if len(datos) != 2 or len(filas) != 2:
        raise ValueError("Se requieren exactamente dos semillas distintas")
    for f in datos.values():
        if (f['a'], f['c'], f['m']) != (1664525, 1013904223, 4294967296) or f['observaciones'] < 1:
            raise ValueError("Configuración de experimento principal inválida")
    return datos


def escribir(ruta, columnas, filas):
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        w = csv.DictWriter(archivo, fieldnames=columnas)
        w.writeheader()
        w.writerows(filas)


def comparar(python, java, salida):
    python, java, salida = Path(python), Path(java), Path(salida)
    cp, cj = configuraciones(python), configuraciones(java)
    if cp != cj:
        raise ValueError("Las configuraciones de Python y Java difieren")
    salida.mkdir(parents=True, exist_ok=True)
    columnas = ["semilla", "observacion", "x_python", "x_java", "u_python", "u_java", "coincidencia"]
    completas, primeras, resumen, graficas, estadisticas = [], [], [], {}, []
    todo_correcto = True
    sp = leer(python / "estadisticas.csv")
    sj = leer(java / "estadisticas.csv")
    indices = []
    for filas in (sp, sj):
        indice = {int(f["semilla"]): f for f in filas}
        if len(filas) != 2 or set(indice) != set(cp):
            raise ValueError("Las estadísticas no corresponden a las dos semillas")
        indices.append(indice)
    for semilla, config in cp.items():
        p = leer(python / f"secuencia_semilla_{semilla}.csv", ["observacion", "x", "u"])
        j = leer(java / f"secuencia_semilla_{semilla}.csv", ["observacion", "x", "u"])
        n = config['observaciones']
        coincidencias, primera = 0, None
        graficas[semilla] = (p, j)
        anterior = semilla
        for i in range(max(n, len(p), len(j))):
            fp, fj = p[i] if i < len(p) else None, j[i] if i < len(j) else None
            correcto = False
            esperado = (config['a'] * anterior + config['c']) % config['m']
            anterior = esperado
            if fp is not None and fj is not None:
                xp, xj = int(fp['x']), int(fj['x'])
                up, uj = float(fp['u']), float(fj['u'])
                # Los formatos decimales se interpretan numéricamente, sin comparar texto.
                correcto = (i < n and int(fp['observacion']) == int(fj['observacion']) == i + 1
                            and xp == xj == esperado and up == uj == xp / config['m']
                            and 0 <= xp < config['m'] and 0 <= up < 1)
            fila = dict(semilla=semilla, observacion=i + 1,
                        x_python=fp['x'] if fp else '', x_java=fj['x'] if fj else '',
                        u_python=fp['u'] if fp else '', u_java=fj['u'] if fj else '',
                        coincidencia='sí' if correcto else 'no')
            completas.append(fila)
            if i < 20:
                primeras.append(fila)
            coincidencias += correcto
            if not correcto and primera is None:
                primera = i + 1
        total = max(n, len(p), len(j))
        diferencias = total - coincidencias
        porcentaje = 100 * coincidencias / total
        todo_correcto &= diferencias == 0
        resumen.append(f"Semilla {semilla}: comparadas={total}; coincidencias={coincidencias}; "
                       f"diferencias={diferencias}; porcentaje={porcentaje:.2f} %; "
                       f"primera diferencia={primera if primera is not None else 'ninguna'}.")
        reales = [calcular([float(f['u']) for f in filas]) for filas in (p, j)]
        for indicador in reales[0]:
            textos = [indice[semilla][indicador] for indice in indices]
            valores = [float(t) if t != '' else None for t in textos]
            def cerca(a, b):
                return a is b if a is None or b is None else math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
            ok = cerca(*valores) and all(cerca(v, r[indicador]) for v, r in zip(valores, reales))
            todo_correcto &= ok
            estadisticas.append(dict(semilla=semilla, indicador=indicador, python=textos[0], java=textos[1],
                                      diferencia_absoluta=abs(valores[0] - valores[1]) if all(v is not None for v in valores) else '',
                                      coincidencia='sí' if ok else 'no'))
    escribir(salida / "comparacion_completa.csv", columnas, completas)
    escribir(salida / "primeras_20_observaciones.csv", columnas, primeras)
    escribir(salida / "comparacion_estadistica.csv",
             ["semilla", "indicador", "python", "java", "diferencia_absoluta", "coincidencia"], estadisticas)
    fig, ejes = plt.subplots(2, 1, figsize=(11, 8), sharex=True, sharey=True)
    for ax, (semilla, (p, j)) in zip(ejes, graficas.items()):
        k = min(80, len(p), len(j))
        ax.plot(range(1, k + 1), [float(f['u']) for f in p[:k]], color=AZUL, linewidth=1, label="Python")
        ax.plot(range(1, k + 1), [float(f['u']) for f in j[:k]], linestyle="none", marker="x",
                color=NARANJA, markersize=4, label="Java")
        ax.set(title=f"Semilla {semilla} · primeras {k} observaciones", ylim=(0, 1), ylabel="U(n)")
        ax.grid(alpha=.18)
        ax.legend(loc="upper right", frameon=False, ncol=2)
    ejes[-1].set_xlabel("Número de observación")
    fig.suptitle("Comparación de resultados auténticos: Python y Java", fontsize=14)
    guardar(fig, salida / "comparacion_python_java.png")
    resumen += ["Estados enteros: igualdad exacta; U: igualdad de double tras interpretar los decimales.",
                "Estadísticas: tolerancias absoluta y relativa 1e-12; se recalculan desde cada CSV.",
                "Resultado final: " + ("CORRECTO" if todo_correcto else "FALLO")]
    texto = "\n".join(resumen) + "\n"
    (salida / "resumen_comparacion.txt").write_text(texto, encoding="utf-8")
    print(texto)
    return todo_correcto


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path, default=RAIZ / "resultados/python")
    parser.add_argument("--java", type=Path, default=RAIZ / "resultados/java")
    parser.add_argument("--salida", type=Path, default=RAIZ / "resultados/comparacion")
    args = parser.parse_args()
    try:
        correcto = comparar(args.python, args.java, args.salida)
    except (ValueError, OSError, KeyError) as error:
        print(f"Error de comparación: {error}", file=sys.stderr)
        return 1
    return 0 if correcto else 1


if __name__ == "__main__":
    raise SystemExit(main())
