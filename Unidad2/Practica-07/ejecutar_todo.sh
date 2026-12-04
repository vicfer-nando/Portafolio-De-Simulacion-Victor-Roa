#!/usr/bin/env bash
set -euo pipefail
cd -- "$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONIOENCODING=utf-8
SEMILLA="${1:-42}"
REPETICIONES="${2:-5}"
CALENTAMIENTOS="${3:-5}"
trap 'codigo=$?; printf "ERROR: etapa detenida (linea %s, codigo %s).\n" "$LINENO" "$codigo" >&2; exit "$codigo"' ERR

for herramienta in python3 java javac; do
    command -v "$herramienta" >/dev/null || { printf 'Falta %s en PATH.\n' "$herramienta" >&2; exit 1; }
done
python3 -c 'import sys; s,r,c=map(int,sys.argv[1:]); assert 0<=s<2**32 and r>=5 and c>=5, "Parametros invalidos"' "$SEMILLA" "$REPETICIONES" "$CALENTAMIENTOS"
mkdir -p resultados/logs resultados/graficos java/bin
rm -f -- resultados/logs/resumen_ejecucion.txt
etapa() {
    local nombre="$1"
    shift
    printf '\n>>> %s\n' "$nombre"
    "$@" 2>&1 | tee "resultados/logs/$nombre.txt"
}
if [[ ! -x .venv-linux/bin/python ]]; then
    etapa crear_entorno python3 -m venv .venv-linux
fi
PYTHON_LOCAL="$PWD/.venv-linux/bin/python"
etapa dependencias "$PYTHON_LOCAL" -m pip install --disable-pip-version-check -r python/requirements.txt
etapa pruebas_python "$PYTHON_LOCAL" python/test_monte_carlo.py
etapa ejecucion_python "$PYTHON_LOCAL" python/main.py --semilla "$SEMILLA" --repeticiones "$REPETICIONES" --calentamientos "$CALENTAMIENTOS"
etapa compilacion_java javac -encoding UTF-8 -d java/bin java/src/*.java
etapa pruebas_java java -cp java/bin Pruebas
etapa ejecucion_java java -cp java/bin Main --semilla "$SEMILLA" --repeticiones "$REPETICIONES" --calentamientos "$CALENTAMIENTOS"
etapa comparacion "$PYTHON_LOCAL" comparar_resultados.py
etapa pruebas_integracion "$PYTHON_LOCAL" python/test_integracion.py
etapa graficos "$PYTHON_LOCAL" python/graficos.py
etapa experimento_semillas "$PYTHON_LOCAL" python/experimento_semillas.py
etapa documentacion "$PYTHON_LOCAL" generar_documentacion.py
etapa verificacion_entrega "$PYTHON_LOCAL" verificar_entrega.py
printf 'EJECUCION COMPLETA: CORRECTA. Pruebas, Java, validacion, graficos y documentos verificados.\n' | tee resultados/logs/resumen_ejecucion.txt
