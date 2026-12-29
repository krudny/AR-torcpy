#!/usr/bin/env bash
# ==============================================================================
# Szablon Slurm dla pojedynczego uruchomienia benchmarku torcpy (mpirun).
# Zapewnia poprawny przydział rdzeni pod wątki (TORCPY_WORKERS + wątek serwera)
# oraz wyłącza wiązanie rdzeni (--bind-to none), aby Slurm/OpenMPI nie przypinały
# wszystkich wątków torcpy do jednego rdzenia.
#
# Przykładowe wywołanie ręczne:
#   sbatch -N 2 --ntasks-per-node=4 --cpus-per-task=2 \
#     --export=ALL,BENCH_SCRIPT=benchmarks/bench_uneven_map.py,MPI_PROCS=8,TORCPY_WORKERS=1,TORCPY_STEALING=True \
#     scripts/slurm/job_torcpy.sh
# ==============================================================================
#SBATCH -J torcpy_run
#SBATCH -A plgar2026-cpu
#SBATCH -p plgrid
#SBATCH -N 1
#SBATCH --ntasks-per-node=4
#SBATCH --cpus-per-task=2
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
MPI_PROCS="${MPI_PROCS:-${SLURM_NTASKS:-4}}"
NODES="${SLURM_JOB_NUM_NODES:-1}"
export TORCPY_WORKERS="${TORCPY_WORKERS:-1}"
export TORCPY_STEALING="$(ares_bool_stealing "${TORCPY_STEALING:-0}")"
export TORCPY_SERVER_YIELDTIME="${TORCPY_SERVER_YIELDTIME:-0.01}"
export TORCPY_WORKER_YIELDTIME="${TORCPY_WORKER_YIELDTIME:-0.01}"
export BENCH_STAGE="${BENCH_STAGE:-manual}"
export SLURM_CPU_BIND=none
EXTRA_ARGS="${EXTRA_ARGS:-}"

# Ostrzeżenie jeśli przydzielono mniej rdzeni na proces niż TORCPY_WORKERS + 1 (serwer)
REQUIRED_CPUS=$((TORCPY_WORKERS + 1))
ALLOC_CPUS="${SLURM_CPUS_PER_TASK:-1}"
if [ "${ALLOC_CPUS}" -lt "${REQUIRED_CPUS}" ]; then
    echo "[WARN] SLURM_CPUS_PER_TASK=${ALLOC_CPUS} < TORCPY_WORKERS+1 (${REQUIRED_CPUS})."
    echo "[WARN] Dla pełnego wykorzystania wątków + wątku serwera użyj --cpus-per-task=${REQUIRED_CPUS}."
fi

if [ -n "${SLURM_JOB_ID:-}" ] && ! grep -qF $'\t'"${SLURM_JOB_ID}"$'\t' "${ARES_SUBMITTED_JOBS_FILE}" 2>/dev/null; then
    ares_record_job "${SLURM_JOB_ID}" "${SLURM_JOB_NAME:-torcpy_run}"
fi

MAP_ARGS=(--bind-to none)
if [ "${NODES}" -gt 1 ]; then
    MAP_ARGS=(--map-by node --bind-to none)
fi

echo "=== [job_torcpy] JobID=${SLURM_JOB_ID:-local} N=${NODES} P=${MPI_PROCS} cpus/task=${ALLOC_CPUS} ==="
echo "    TORCPY_WORKERS=${TORCPY_WORKERS} TORCPY_STEALING=${TORCPY_STEALING} SY=${TORCPY_SERVER_YIELDTIME} WY=${TORCPY_WORKER_YIELDTIME}"
echo "    CMD: mpirun -n ${MPI_PROCS} ${MAP_ARGS[*]} python3 ${BENCH_SCRIPT} --library torcpy --nodes ${NODES} --stealing ${TORCPY_STEALING} ${EXTRA_ARGS}"

cd "${PROJECT_ROOT}"
# shellcheck disable=SC2086
mpirun -n "${MPI_PROCS}" \
    "${MAP_ARGS[@]}" \
    -x TORCPY_WORKERS \
    -x TORCPY_STEALING \
    -x TORCPY_SERVER_YIELDTIME \
    -x TORCPY_WORKER_YIELDTIME \
    -x BENCH_STAGE \
    -x ARES_RAW_RESULTS_DIR \
    -x PYTHONPATH \
    -x OMP_NUM_THREADS \
    -x OPENBLAS_NUM_THREADS \
    -x MKL_NUM_THREADS \
    python3 "${BENCH_SCRIPT}" \
    --library torcpy \
    --nodes "${NODES}" \
    --stealing "${TORCPY_STEALING}" \
    ${EXTRA_ARGS}
