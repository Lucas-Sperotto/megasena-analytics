#!/bin/bash
#SBATCH --job-name=megasena-mc
#SBATCH --cpus-per-task=4
#SBATCH --mem=512M
#SBATCH --time=00:30:00
#SBATCH --output=megasena-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
mkdir -p reports
python3 -m megasena simulate --trials 1000000 --workers "${SLURM_CPUS_PER_TASK}" --seed 42 > "reports/simulate-${SLURM_JOB_ID}.json"
