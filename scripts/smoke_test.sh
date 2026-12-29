#!/usr/bin/env bash
# ==============================================================================
# Szybki smoke test (limit 5 minut) na klastrze Ares.
# Weryfikuje:
#   1) poprawność środowiska (brak Condy, moduł mpi4py/3.1.5-gompi-2023b, .venv),
#   2) test bazowy benchmarks/test_map.py (200 zadań, 2 węzły, 8 procesów MPI, 16 CPU),
#   3) mini-wersje obu benchmarków (sequential, torcpy, multiprocessing, mpi4py.futures),
#   4) zapis surowych CSV i scalanie przez scripts/merge_results.py.
#
# Uruchomienie:
#   sbatch scripts/smoke_test.sh
# ==============================================================================
#SBATCH -J torcpy_smoke
#SBATCH -A plgar2026-cpu
#SBATCH -p plgrid
#SBATCH -N 2
#SBATCH --ntasks-per-node=4
#SBATCH --cpus-per-task=2
#SBATCH --time=00:05:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err

set -euo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}}"
export PROJECT_ROOT

# shellcheck disable=SC1091
source "${PROJECT_ROOT}/config/ares.env"
ares_prepare_dirs
ares_load_env

export BENCH_STAGE="smoke"
export SLURM_CPU_BIND=none
export TORCPY_WORKERS=1
export TORCPY_STEALING="True"
export TORCPY_SERVER_YIELDTIME=0.01
export TORCPY_WORKER_YIELDTIME=0.01

if [ -n "${SLURM_JOB_ID:-}" ] && ! grep -qF $'\t'"${SLURM_JOB_ID}"$'\t' "${ARES_SUBMITTED_JOBS_FILE}" 2>/dev/null; then
    ares_record_job "${SLURM_JOB_ID}" "smoke_test"
fi

NODES="${SLURM_JOB_NUM_NODES:-2}"
MPI_PROCS="${SLURM_NTASKS:-8}"

cd "${PROJECT_ROOT}"

echo "=================================================================="
echo "SMOKE TEST | JobID=${SLURM_JOB_ID:-local} | Nodes=${NODES} | MPI=${MPI_PROCS} | CPUs/task=${SLURM_CPUS_PER_TASK:-2}"
echo "Węzły: ${SLURM_JOB_NODELIST:-localhost}"
echo "Python: $(command -v python3) ($(python3 --version))"
echo "=================================================================="

echo ""
echo "--- [1/5] Bazowy test torc.map (200 zadań, 2 węzły, 8 procesów) ---"
mpirun -n "${MPI_PROCS}" --map-by node --bind-to none \
    -x TORCPY_WORKERS -x TORCPY_STEALING -x PYTHONPATH \
    -x OMP_NUM_THREADS -x OPENBLAS_NUM_THREADS -x MKL_NUM_THREADS \
    python3 benchmarks/test_map.py --tasks 200 --stealing 1

echo ""
echo "--- [2/5] Mini-benchmark: sequential (T_1) ---"
python3 benchmarks/bench_uneven_map.py \
    --library sequential --tasks 48 --base-work 1500 --repeats 1 --stage smoke --notes "smoke_T1"
python3 benchmarks/bench_fibonacci.py \
    --library sequential --n 33 --cutoff 26 --repeats 1 --stage smoke --notes "smoke_T1"

echo ""
echo "--- [3/5] Mini-benchmark: torcpy (2 węzły, 8 procesów) ---"
mpirun -n "${MPI_PROCS}" --map-by node --bind-to none \
    -x TORCPY_WORKERS -x TORCPY_STEALING -x TORCPY_SERVER_YIELDTIME -x TORCPY_WORKER_YIELDTIME \
    -x BENCH_STAGE -x ARES_RAW_RESULTS_DIR -x PYTHONPATH \
    -x OMP_NUM_THREADS -x OPENBLAS_NUM_THREADS -x MKL_NUM_THREADS \
    python3 benchmarks/bench_uneven_map.py \
    --library torcpy --nodes "${NODES}" --tasks 48 --base-work 1500 --chunksize 2 --stealing 1 --repeats 1 --stage smoke

mpirun -n "${MPI_PROCS}" --map-by node --bind-to none \
    -x TORCPY_WORKERS -x TORCPY_STEALING -x TORCPY_SERVER_YIELDTIME -x TORCPY_WORKER_YIELDTIME \
    -x BENCH_STAGE -x ARES_RAW_RESULTS_DIR -x PYTHONPATH \
    -x OMP_NUM_THREADS -x OPENBLAS_NUM_THREADS -x MKL_NUM_THREADS \
    python3 benchmarks/bench_fibonacci.py \
    --library torcpy --nodes "${NODES}" --n 33 --cutoff 26 --stealing 1 --repeats 1 --stage smoke

echo ""
echo "--- [4/5] Mini-benchmark: multiprocessing (1 węzeł, 4 procesy) & mpi4py.futures (2 węzły, 1+7) ---"
python3 benchmarks/bench_uneven_map.py \
    --library multiprocessing --workers 4 --tasks 48 --base-work 1500 --repeats 1 --stage smoke
python3 benchmarks/bench_fibonacci.py \
    --library multiprocessing --workers 4 --n 33 --cutoff 26 --repeats 1 --stage smoke

mpirun -n "${MPI_PROCS}" --map-by node --bind-to none \
    -x BENCH_STAGE -x ARES_RAW_RESULTS_DIR -x PYTHONPATH \
    -x OMP_NUM_THREADS -x OPENBLAS_NUM_THREADS -x MKL_NUM_THREADS \
    python3 -m mpi4py.futures benchmarks/bench_uneven_map.py \
    --library mpi4py_futures --nodes "${NODES}" --tasks 48 --base-work 1500 --repeats 1 --stage smoke

mpirun -n "${MPI_PROCS}" --map-by node --bind-to none \
    -x BENCH_STAGE -x ARES_RAW_RESULTS_DIR -x PYTHONPATH \
    -x OMP_NUM_THREADS -x OPENBLAS_NUM_THREADS -x MKL_NUM_THREADS \
    python3 -m mpi4py.futures benchmarks/bench_fibonacci.py \
    --library mpi4py_futures --nodes "${NODES}" --n 33 --cutoff 26 --repeats 1 --stage smoke

echo ""
echo "--- [5/5] Scalanie wyników CSV ---"
python3 scripts/merge_results.py

echo ""
echo "SMOKE TEST ZAKOŃCZONY SUKCESEM!"
