#!/usr/bin/env bash
# Run from any directory; verify public originals, not absent private archives.
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum -c docs/experiments/2026-12-11-12/supplement/SHA256SUMS.txt
(
  cd docs/audits/2026-12-12
  # Exactly one known binary is intentionally local. Do not ignore other missing files.
  grep -vE '^[0-9a-f]{64}  claude/scripts_auditoria\.zip$' SHA256SUMS.txt | sha256sum -c -
)
echo "Public evidence verified (24 supplements + 14 original text files). Private ZIPs excluded."
