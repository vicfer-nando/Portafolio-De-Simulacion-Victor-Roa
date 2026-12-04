#!/usr/bin/env bash
set -euo pipefail

RAIZ="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RAIZ"
command -v python3 >/dev/null || { echo 'Falta Python 3.10 o posterior.' >&2; exit 1; }
command -v java >/dev/null || { echo 'Falta Java JDK 17 o posterior.' >&2; exit 1; }
command -v javac >/dev/null || { echo 'Falta el compilador javac.' >&2; exit 1; }
PYTHON="$RAIZ/.venv/bin/python"
[[ -x "$PYTHON" ]] || { echo 'Configure primero el entorno .venv como indica README.md.' >&2; exit 1; }
"$PYTHON" -c 'import sys; assert sys.version_info >= (3, 10), "Se requiere Python >= 3.10"'

[[ $# -eq 0 ]] || { echo 'Este script ejecuta la configuración predeterminada. Use las aplicaciones individuales para otros argumentos.' >&2; exit 1; }
"$PYTHON" "$RAIZ/python/main.py"
COMPILACION="$(mktemp -d)"
trap 'rm -rf -- "$COMPILACION"' EXIT
javac -encoding UTF-8 -d "$COMPILACION" "$RAIZ"/java/src/*.java
java -Djava.awt.headless=true -cp "$COMPILACION" Main
"$PYTHON" "$RAIZ/scripts/comparar_resultados.py"
echo 'Práctica N.º 05 completada: secuencias y estadísticas verificadas.'
