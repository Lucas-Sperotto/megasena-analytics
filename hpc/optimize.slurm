#!/bin/bash
#SBATCH --job-name=megasena-opt
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=02:00:00
#SBATCH --output=megasena-opt-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
mkdir -p reports
python3 -m megasena optimize --games 20 --candidates 1000 --method compare --iterations 200 --seed 42 --exact-probabilities > "reports/optimization-${SLURM_JOB_ID}.json"
