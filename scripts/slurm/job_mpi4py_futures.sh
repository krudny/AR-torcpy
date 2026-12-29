#!/usr/bin/env bash
# ==============================================================================
# Szablon Slurm dla pojedynczego uruchomienia mpi4py.futures.
# WAŻNE: W mpi4py.futures proces rank 0 pełni rolę mastera i NIE wykonuje obliczeń,
# więc wymagane jest co najmniej MPI_PROCS=2 (1 master + 1 worker).
# ==============================================================================
#SBATCH -J mpi4py_fut_run
#SBATCH -A plgar2026-cpu
#SBATCH -p plgrid
#SBATCH -N 2
#SBATCH --ntasks-per-node=5
#SBATCH --cpus-per-task=1
#SBATCH --time=00:20:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err

set -euo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}}"
export PROJECT_ROOT

# shellcheck disable=SC1091
source "${PROJECT_ROOT}/config/ares.env"
ares_prepare_dirs
ares_load_env

BENCH_SCRIPT="${BENCH_SCRIPT:-benchmarks/bench_uneven_map.py}"
MPI_PROCS="${MPI_PROCS:-${SLURM_NTASKS:-2}}"
NODES="${SLURM_JOB_NUM_NODES:-1}"
export BENCH_STAGE="${BENCH_STAGE:-manual}"
export SLURM_CPU_BIND=none
EXTRA_ARGS="${EXTRA_ARGS:-}"

if [ "${MPI_PROCS}" -lt 2 ]; then
    echo "[ERROR] mpi4py.futures wymaga MPI_PROCS >= 2 (1 master + >=1 worker), podano: ${MPI_PROCS}" >&2
    exit 1
fi

if [ -n "${SLURM_JOB_ID:-}" ] && ! grep -qF $'\t'"${SLURM_JOB_ID}"$'\t' "${ARES_SUBMITTED_JOBS_FILE}" 2>/dev/null; then
    ares_record_job "${SLURM_JOB_ID}" "${SLURM_JOB_NAME:-mpi4py_fut_run}"
fi

MAP_ARGS=(--bind-to none)
if [ "${NODES}" -gt 1 ]; then
    MAP_ARGS=(--map-by node --bind-to none)
fi

echo "=== [job_mpi4py_futures] JobID=${SLURM_JOB_ID:-local} N=${NODES} P=${MPI_PROCS} (workers=$((MPI_PROCS - 1))) ==="
cd "${PROJECT_ROOT}"
# shellcheck disable=SC2086
mpirun -n "${MPI_PROCS}" \
    "${MAP_ARGS[@]}" \
    -x BENCH_STAGE \
    -x ARES_RAW_RESULTS_DIR \
    -x PYTHONPATH \
    -x OMP_NUM_THREADS \
    -x OPENBLAS_NUM_THREADS \
    -x MKL_NUM_THREADS \
    python3 -m mpi4py.futures "${BENCH_SCRIPT}" \
    --library mpi4py_futures \
    --nodes "${NODES}" \
    ${EXTRA_ARGS}
