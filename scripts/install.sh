#!/usr/bin/env bash
# Local installation; no sudo, no service changes, no automatic network fetch.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
profile="${1:-core}"
[[ $# -le 1 ]] || { echo "Usage: bash scripts/install.sh [core|science|full]" >&2; exit 2; }
case "$profile" in core|science|full) ;; *) echo "Invalid profile" >&2; exit 2;; esac
python3 -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ required"'
mkdir -p data reports
# Keep independent environments for legacy CPUs and optional scientific stacks.
venv="${MEGASENA_VENV:-.venv}"
if [[ ! -x "$venv/bin/python" ]]; then python3 -m venv "$venv"; fi
PY="$venv/bin/python"
if [[ "$profile" != core ]]; then
  "$PY" -m pip install -r requirements-bulk.txt -r requirements-optimization.txt -r requirements-ml.txt
fi
if [[ "$profile" == full ]]; then
  "$PY" -m pip install -r requirements-xgboost.txt -r requirements-parquet.txt
  "$PY" -m pip install -r requirements-deep.txt
fi
# Native wheels can install successfully yet crash with SIGILL on older CPUs.
# Probe each installed scientific module in a separate process before acceptance.
# Do not uninstall packages or silently switch environments on failure.
ulimit -c 0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for mod in numpy scipy sklearn xgboost torch pyarrow; do
  if "$PY" -c 'import importlib.util,sys; sys.exit(0 if importlib.util.find_spec(sys.argv[1]) else 1)' "$mod"; then
    if "$PY" -c 'import importlib,sys; m=importlib.import_module(sys.argv[1]); print(sys.argv[1], getattr(m,"__version__","unknown"))' "$mod"; then
      :
    else
      rc=$?
      echo "Scientific import failed: $mod (exit $rc)." >&2
      echo "For legacy CPU use a NEW core environment: MEGASENA_VENV=data/venv-core bash scripts/install.sh core" >&2
      echo "Existing environment preserved. Scientific compatibility requires separate validation." >&2
      exit "$rc"
    fi
  fi
done
"$PY" -m megasena.ops preflight
PYTHON="$PY" bash scripts/acceptance.sh
echo "Installation and local tests completed; review skips and release gates before services."
