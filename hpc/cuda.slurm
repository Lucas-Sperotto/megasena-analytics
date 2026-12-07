#!/bin/bash
#SBATCH --job-name=megasena-cuda
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=1
#SBATCH --mem=512M
#SBATCH --time=01:00:00
#SBATCH --output=megasena-cuda-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
mkdir -p reports
# Build before submission with a compatible CUDA toolkit/architecture.
hpc/bin/cuda simulate "${TRIALS:-10000000}" "${SEED:-42}" > "reports/hpc-cuda-${SLURM_JOB_ID}.json"
