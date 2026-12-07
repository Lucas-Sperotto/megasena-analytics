#!/bin/bash
#SBATCH --job-name=megasena-mpi
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=2
#SBATCH --cpus-per-task=1
#SBATCH --mem=512M
#SBATCH --time=01:00:00
#SBATCH --output=megasena-mpi-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
mkdir -p reports
# Build before submission on a compatible node; shared filesystem required.
srun hpc/bin/mpi simulate "${TRIALS:-10000000}" "${SEED:-42}" > "reports/hpc-mpi-${SLURM_JOB_ID}.json"
