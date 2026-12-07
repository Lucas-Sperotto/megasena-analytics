#!/bin/bash
#SBATCH --job-name=megasena-pipeline
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=04:00:00
#SBATCH --output=megasena-pipeline-%j.out
set -euo pipefail
umask 077
cd "${SLURM_SUBMIT_DIR}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
"${PYTHON:-python3}" -m megasena pipeline --id "slurm-${SLURM_JOB_ID}" --config config/pipeline.json
