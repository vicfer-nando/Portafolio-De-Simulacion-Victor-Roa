#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export MPLBACKEND=Agg PYTHONUTF8=1
cd "simul_lineas_espera"
if [[ ! -x .venv/bin/python ]]; then
    python3 -m venv .venv
fi
py=.venv/bin/python
"$py" -m pip install --disable-pip-version-check -r requirements.txt
"$py" main.py "$@"
