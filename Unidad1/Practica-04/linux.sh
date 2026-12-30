#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export MPLBACKEND=Agg PYTHONUTF8=1
cd "Practica 4"
mkdir -p target/classes
javac --release 17 -encoding UTF-8 -d target/classes src/main/java/sir/*.java src/main/java/sir/*/*.java
java -Dfile.encoding=UTF-8 -cp target/classes sir.Main "$@"
