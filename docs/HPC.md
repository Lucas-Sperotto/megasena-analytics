# HPC / Processamento de alto desempenho v0.5

Native targets C11, C++17, OpenMP, MPI and CUDA share the same integer kernel. Python is a reference implementation. The experiment draws six distinct numbers from 60 and counts matches to the fixed set 1..6; by symmetry this is representative of any fixed simple combination under the null. No actual tickets are purchased. Existing v0.1 simulation remains separate. Historical inference, optimization and backtesting are not accelerated yet.

Each simulation index determines its pseudorandom state from the 64-bit seed and a mixing function; unsigned overflow is intentional. SplitMix64-style mixing and rejection sampling eliminate modulo bias; duplicate numbers are discarded. This is not a cryptographic generator, nor independently certified for statistical independence of streams. Same mode, seed and index count should produce identical histograms regardless of worker count. Native maximum: 10^12 indices, practical runtime depends on hardware. Python reference capped at 2 million.

Exact enumeration uses lexicographic unranking for all C(60,6)=50,063,860 draws. Full histogram must equal C(6,k)C(54,6-k). Prefix enumeration is deterministic but not a representative random sample. No giant output file: seven uint64 counters only.

## Build and run

    make -C hpc cpu
    python3 -m megasena hpc --backends python c cpp openmp --trials 100000 --workers 2 --repeats 3
    python3 -m megasena hpc --backends c cpp openmp --mode enumerate --workers 2 --repeats 1

MPI requires compiler/launcher installed (e.g. Open MPI); CUDA requires nvcc and a compatible NVIDIA GPU. Install only on authorized nodes, not automatically on the master.

    make -C hpc mpi
    python3 -m megasena hpc --backends c mpi --trials 1000000 --workers 2
    make -C hpc cuda
    MEGASENA_TEST_CUDA=1 python3 -m unittest discover -s tests -p test_hpc.py -v
    python3 -m megasena hpc --backends c cuda --trials 1000000 --repeats 3

Use a compiler architecture flag via NVFLAGS if needed. CUDA is not executed by standard CPU CI; the optional compile workflow checks compilation only. MPI uses rank partitions and MPI_Reduce; standalone tests use local ranks, not multi-node deployment. CUDA uses per-block shared histograms and atomic reduction, with grid-stride loops.

## Benchmark methodology

JSON contains histogram, backend, workers, seed, trial count, median kernel/compute and wall seconds, throughput, cross-backend speedup relative to serial C (or another selected reference), and separate parallel speedup and CPU efficiency from the same executable at one worker. Timing boundaries differ: CPU compute includes histogram accumulation; MPI includes local computation and reduction; CUDA includes launch, sync and result copy but excludes initialization/allocation. Python includes interpreter loop. Wall timing includes subprocess/launcher startup; Python wall defaults to measured loop. GPU worker count denotes launched threads, not comparable CPU cores. Efficiency only reported for OpenMP/MPI with a measured one-worker baseline of that same binary. CPU affinity is reported where available; multi-node MPI requires checking allocated slots. Legacy efficiency values are not equivalent. Do not infer hardware superiority from mismatched timings; compare same workload, compiler flags, allocation, repeated runs and topology. Capture lscpu, compiler version, MPI version, GPU/driver metadata separately. Reports include executable SHA-256. Missing backends and disagreements fail explicitly.

## Slurm

    TRIALS=10000000 sbatch hpc/simulate-native.slurm
    make -C hpc mpi
    TRIALS=10000000 sbatch hpc/mpi.slurm
    make -C hpc cuda
    TRIALS=10000000 sbatch hpc/cuda.slurm

Scripts are templates: confirm partition, resources, MPI integration (srun/PMI), shared filesystem, compatible binaries and GPU before submission. MPI script requests two nodes, two ranks per node; CUDA requires one GPU. Each writes local JSON in reports/. Run only within allocated resources. For multi-node MPI the launcher and nodes must use compatible MPI builds. No installation of packages, Slurm changes or GPU assumptions on Stargate. For a large simulation use a compute node and a time limit; do not run 10^9 trials on master without measurements.
