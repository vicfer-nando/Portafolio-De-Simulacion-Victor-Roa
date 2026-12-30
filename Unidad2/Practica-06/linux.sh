#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export MPLBACKEND=Agg PYTHONUTF8=1
if [[ ! -x .venv/bin/python ]]; then
    python3 -m venv .venv
fi
py=.venv/bin/python
"$py" -m pip install --disable-pip-version-check -r python/requirements.txt
mkdir -p resultados java/build
jar=java/lib/commons-math3-3.6.1.jar
[[ -s "$jar" ]] || { echo "Falta $jar" >&2; exit 1; }
"$py" python/verificar.py 2>&1 | tee resultados/verificacion_python.txt
"$py" python/main.py
javac -encoding UTF-8 -cp "$jar" -d java/build java/src/main/java/ape006/*.java
java -Dfile.encoding=UTF-8 -cp "java/build:$jar" ape006.Verificacion 2>&1 | tee resultados/verificacion_java.txt
java -Dfile.encoding=UTF-8 -cp "java/build:$jar" ape006.Main
java -version > resultados/entorno_java.txt 2>&1
"$py" comparar_resultados.py
