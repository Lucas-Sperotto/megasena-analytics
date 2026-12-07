#!/bin/bash
#SBATCH --job-name=megasena-eval
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=04:00:00
#SBATCH --output=megasena-eval-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
: "${START:?set START to first test contest}"
: "${END:?set END to final test contest}"
mkdir -p reports
python3 -m megasena evaluate --start "$START" --end "$END" --games 10 --seeds 42 43 44 --bootstrap-reps 999 --block 10 > "reports/evaluate-${SLURM_JOB_ID}.json"
