#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
OUT="reports/acceptance-$(date -u +%Y%m%dT%H%M%SZ)-$$"
mkdir -p "$OUT"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
{
  git rev-parse HEAD || true
  "$PYTHON" --version
  uname -a
  command -v lscpu >/dev/null && lscpu || true
  command -v gcc >/dev/null && gcc --version || true
} > "$OUT/environment.txt" 2>&1
"$PYTHON" -m pip freeze > "$OUT/packages.txt" 2>&1 || true
"$PYTHON" -m compileall -q megasena tests
"$PYTHON" -m unittest discover -s tests -v 2>&1 | tee "$OUT/tests.log"
if [[ "${NATIVE:-0}" == 1 ]]; then
  make -C hpc cpu 2>&1 | tee "$OUT/build.log"
  "$PYTHON" -m unittest discover -s tests -p test_hpc.py -v 2>&1 | tee "$OUT/native-tests.log"
  "$PYTHON" -m megasena hpc --backends c cpp openmp --trials 100000 --workers 2 --repeats 3 > "$OUT/benchmark.json"
  if [[ "${EXACT:-0}" == 1 ]]; then
    "$PYTHON" -m megasena hpc --backends c cpp openmp --mode enumerate --workers 2 --repeats 1 > "$OUT/enumeration.json"
  fi
fi
printf 'Local acceptance commands passed; review skipped tests and external gates.\n' > "$OUT/status.txt"
printf 'Evidence: %s\n' "$OUT"
