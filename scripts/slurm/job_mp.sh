#!/usr/bin/env bash
# ==============================================================================
# Szablon Slurm dla pojedynczego uruchomienia multiprocessing / sequential (1 węzeł).
# ==============================================================================
#SBATCH -J mp_run
#SBATCH -A plgar2026-cpu
#SBATCH -p plgrid
#SBATCH -N 1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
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
LIB_NAME="${LIB_NAME:-multiprocessing}"
MP_WORKERS="${MP_WORKERS:-${SLURM_CPUS_PER_TASK:-4}}"
export BENCH_STAGE="${BENCH_STAGE:-manual}"
EXTRA_ARGS="${EXTRA_ARGS:-}"

if [ -n "${SLURM_JOB_ID:-}" ] && ! grep -qF $'\t'"${SLURM_JOB_ID}"$'\t' "${ARES_SUBMITTED_JOBS_FILE}" 2>/dev/null; then
    ares_record_job "${SLURM_JOB_ID}" "${SLURM_JOB_NAME:-mp_run}"
fi

echo "=== [job_mp] JobID=${SLURM_JOB_ID:-local} lib=${LIB_NAME} workers=${MP_WORKERS} ==="
cd "${PROJECT_ROOT}"
# shellcheck disable=SC2086
python3 "${BENCH_SCRIPT}" \
    --library "${LIB_NAME}" \
    --workers "${MP_WORKERS}" \
    --nodes 1 \
    ${EXTRA_ARGS}
