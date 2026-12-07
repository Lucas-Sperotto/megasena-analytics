#!/bin/bash
#SBATCH --job-name=megasena-ml
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=04:00:00
#SBATCH --output=megasena-ml-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
: "${START:?first test contest required}"
: "${END:?last test contest required}"
mkdir -p reports
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
"${PYTHON:-.venv/bin/python}" -m megasena ml --start "$START" --end "$END" --models uniform bayes logistic forest mlp ensemble --refit 50 --train-window 500 > "reports/ml-${SLURM_JOB_ID}.json"
