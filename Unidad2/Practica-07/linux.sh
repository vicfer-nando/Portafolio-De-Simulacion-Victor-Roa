#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export MPLBACKEND=Agg PYTHONUTF8=1
bash ejecutar_todo.sh "$@"
