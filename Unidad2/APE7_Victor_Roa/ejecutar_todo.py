"""Ejecutor portable adicional para equipos que restringen scripts PowerShell."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys

RAIZ = Path(__file__).resolve().parent


def etapa(nombre, comando):
    print(f"\n>>> {nombre}", flush=True)
    ruta = RAIZ / "resultados/logs" / f"{nombre}.txt"
    with ruta.open("w", encoding="utf-8") as registro:
        with subprocess.Popen([str(x) for x in comando], cwd=RAIZ, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") as proceso:
            for linea in proceso.stdout:
                print(linea, end="", flush=True)
                registro.write(linea)
            codigo = proceso.wait()
        if codigo != 0:
            raise RuntimeError(f"Fallo en {nombre} (código {codigo}). Consultar {ruta}")
        if nombre == "compilacion_java":
            registro.write("Compilación javac completada correctamente, código de salida 0.\n")
            print("Compilación javac completada correctamente, código de salida 0.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semilla", type=int, default=42)
    parser.add_argument("--repeticiones", type=int, default=5)
    parser.add_argument("--calentamientos", type=int, default=5)
    args = parser.parse_args()
    if not (0 <= args.semilla < 2**32 and args.repeticiones >= 5 and args.calentamientos >= 5):
        parser.error("Semilla válida: [0,2^32); repeticiones y calentamientos: al menos 5.")
    for herramienta in ("java", "javac"):
        if shutil.which(herramienta) is None:
            parser.exit(1, f"Falta {herramienta} en PATH.\n")
    for carpeta in ("resultados/logs", "resultados/graficos", "java/bin"):
        (RAIZ / carpeta).mkdir(parents=True, exist_ok=True)
    resumen = RAIZ / "resultados/logs/resumen_ejecucion.txt"
    resumen.unlink(missing_ok=True)
    entorno = RAIZ / (".venv" if sys.platform == "win32" else ".venv-linux")
    python_local = entorno / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    try:
        if not python_local.exists():
            etapa("crear_entorno", [sys.executable, "-m", "venv", entorno])
        etapa("dependencias", [python_local, "-m", "pip", "install", "--disable-pip-version-check", "-r", "python/requirements.txt"])
        etapa("version_javac", ["javac", "-version"])
        etapa("version_java", ["java", "-version"])
        etapa("pruebas_python", [python_local, "python/test_monte_carlo.py"])
        opciones = ["--semilla", str(args.semilla), "--repeticiones", str(args.repeticiones),
                    "--calentamientos", str(args.calentamientos)]
        etapa("ejecucion_python", [python_local, "python/main.py", *opciones])
        fuentes = sorted((RAIZ / "java/src").glob("*.java"))
        etapa("compilacion_java", ["javac", "-encoding", "UTF-8", "-d", "java/bin", *fuentes])
        etapa("pruebas_java", ["java", "-cp", "java/bin", "Pruebas"])
        etapa("ejecucion_java", ["java", "-cp", "java/bin", "Main", *opciones])
        for nombre, archivo in (("comparacion", "comparar_resultados.py"), ("pruebas_integracion", "python/test_integracion.py"),
                                ("graficos", "python/graficos.py"),
                                ("experimento_semillas", "python/experimento_semillas.py"),
                                ("documentacion", "generar_documentacion.py"),
                                ("verificacion_entrega", "verificar_entrega.py")):
            etapa(nombre, [python_local, archivo])
        mensaje = "EJECUCIÓN COMPLETA: CORRECTA. Pruebas, Java, validación, gráficos y documentos verificados.\n"
        resumen.write_text(mensaje, encoding="utf-8")
        print(mensaje)
    except (OSError, RuntimeError) as error:
        resumen.write_text(f"EJECUCIÓN COMPLETA: ERROR\n{error}\n", encoding="utf-8")
        parser.exit(1, f"Se detuvo la ejecución: {error}\n")


if __name__ == "__main__":
    main()
