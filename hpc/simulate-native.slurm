#!/bin/bash
#SBATCH --job-name=megasena-omp
#SBATCH --cpus-per-task=4
#SBATCH --mem=512M
#SBATCH --time=01:00:00
#SBATCH --output=megasena-omp-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
mkdir -p reports
make -C hpc cpu
python3 -m megasena hpc --backends c openmp --trials "${TRIALS:-10000000}" --workers "$SLURM_CPUS_PER_TASK" --repeats 3 > "reports/hpc-omp-${SLURM_JOB_ID}.json"
