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
if [[ ! -x .venv/bin/python ]]; then python3 -m venv .venv; fi
PY=.venv/bin/python
if [[ "$profile" != core ]]; then
  "$PY" -m pip install -r requirements-bulk.txt -r requirements-optimization.txt -r requirements-ml.txt
fi
if [[ "$profile" == full ]]; then
  "$PY" -m pip install -r requirements-xgboost.txt -r requirements-parquet.txt
  "$PY" -m pip install -r requirements-deep.txt
fi
"$PY" -m megasena.ops preflight
PYTHON="$PY" bash scripts/acceptance.sh
echo "Installation and local tests completed; review skips and release gates before services."
