#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
mkdir -p data reports
# Separate scheduler lock covers sync + pipeline; never run another collector manually in parallel.
exec 9>data/.daily.lock
flock -n 9 || { echo "Daily job already running" >&2; exit 1; }
PYTHON="${PYTHON:-python3}"
RUN_ID="${RUN_ID:-daily-$(date -u +%Y%m%dT%H%M%SZ)}"
"$PYTHON" -m megasena sync
"$PYTHON" -m megasena pipeline --id "$RUN_ID" --config config/pipeline.json
