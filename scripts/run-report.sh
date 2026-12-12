#!/usr/bin/env bash
# Run a read-only analysis without exposing an empty/partial JSON as a result.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
if [[ $# -lt 3 ]]; then
  echo "Usage: bash scripts/run-report.sh NEW_DIRECTORY DB infer|report|audit-db [arguments]" >&2
  exit 2
fi
OUT="$1"; DB="$2"; CMD="$3"; shift 3
case "$CMD" in infer|report|audit-db) ;; *) echo "Unsupported read-only command" >&2; exit 2;; esac
[[ -f "$DB" ]] || { echo "Database not found: $DB" >&2; exit 2; }
PYTHON="${PYTHON:-python3}"
mkdir -- "$OUT"
printf 'running\n' > "$OUT/status.txt"
finish() {
  local rc=$?
  if (( rc != 0 )); then
    printf 'failed %s\n' "$rc" > "$OUT/status.txt"
    echo "Analysis failed ($rc): $OUT/stderr.log" >&2
  fi
}
trap finish EXIT
{
  date -u +%FT%TZ
  git rev-parse HEAD
  printf '%q ' "$PYTHON" -m megasena --db "$DB" "$CMD" "$@"
  printf '\n'
} > "$OUT/command.txt"
"$PYTHON" -m megasena --db "$DB" "$CMD" "$@" > "$OUT/result.tmp" 2> "$OUT/stderr.log"
"$PYTHON" - "$OUT/result.tmp" <<'PY'
import json
import sys
from pathlib import Path

def invalid(value):
    raise ValueError("Non-finite JSON: " + value)

with Path(sys.argv[1]).open(encoding="utf-8") as f:
    obj = json.load(f, parse_constant=invalid)
if not isinstance(obj, dict) or "provenance" not in obj:
    raise ValueError("Invalid report")
PY
mv -- "$OUT/result.tmp" "$OUT/result.json"
printf 'complete\n' > "$OUT/status.txt"
echo "Report: $OUT/result.json"
