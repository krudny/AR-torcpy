#!/usr/bin/env bash
# ==============================================================================
# Orkiestrator ETAPU 3: strojenie parametrów torcpy.
# Porównuje ustawienia domyślne torcpy (stealing=0, chunksize=1, yieldtime=0.01)
# z kombinacjami chunksize oraz TORCPY_SERVER_YIELDTIME / TORCPY_WORKER_YIELDTIME.
# Grupuje wszystkie kombinacje w 2 zlecenia Slurma (1 węzeł i 2 węzły).
#
# Użycie:
#   bash scripts/run_stage3_tuning.sh
#   bash scripts/run_stage3_tuning.sh --dry-run
#   bash scripts/run_stage3_tuning.sh --repeats 3 --only s3_2nodes_tuning
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# shellcheck disable=SC1091
source "${PROJECT_ROOT}/config/ares.env"
ares_prepare_dirs

DRY_RUN=0
REPEATS="${DEFAULT_REPEATS}"
ONLY_TAG=""

while [ $# -gt 0 ]; do
    case "$1" in
        --dry-run) DRY_RUN=1; shift ;;
        --repeats) REPEATS="$2"; shift 2 ;;
        --only) ONLY_TAG="$2"; shift 2 ;;
        -h|--help)
            echo "Użycie: bash scripts/run_stage3_tuning.sh [--dry-run] [--repeats N] [--only TAG]"
            echo "Dostępne tagi: s3_1node_tuning, s3_2nodes_tuning"
            exit 0
            ;;
        *)
            echo "[ERROR] Nieznana opcja: $1" >&2
            exit 1
            ;;
    esac
done

submit_tuning_group() {
    local tag="$1"
    local nodes="$2"
    local ntasks_per_node="$3"
    local cpus_per_task="$4"
    local walltime="$5"

    if [ -n "${ONLY_TAG}" ] && [ "${ONLY_TAG}" != "${tag}" ]; then
        return 0
    fi

    local cmd=(
        sbatch
        --parsable
        -J "${tag}"
        -A "${ARES_ACCOUNT}"
        -p "${ARES_PARTITION}"
        -N "${nodes}"
        "--ntasks-per-node=${ntasks_per_node}"
        "--cpus-per-task=${cpus_per_task}"
        "--time=${walltime}"
        "--output=${ARES_LOGS_DIR}/%x_%j.out"
        "--error=${ARES_LOGS_DIR}/%x_%j.err"
        "--export=ALL,PROJECT_ROOT=${PROJECT_ROOT},BATCH_MODE=${tag},REPEATS=${REPEATS}"
        "${PROJECT_ROOT}/scripts/slurm/batch_runner.sh"
    )

    if [ "${DRY_RUN}" -eq 1 ]; then
        echo "[DRY-RUN] ${cmd[*]}"
    else
        local job_id
        job_id="$("${cmd[@]}" | cut -d';' -f1)"
        ares_record_job "${job_id}" "${tag}"
        echo "[SUBMITTED] ${tag} -> JobID=${job_id} (N=${nodes}, tasks/node=${ntasks_per_node}, cpus/task=${cpus_per_task}, time=${walltime})"
    fi
}

echo "=== ETAP 3: strojenie parametrów torcpy (repeats=${REPEATS}) ==="

# 1 węzeł (8 procesów x 2 CPU = 16 CPU) [szac. ~8 min]
submit_tuning_group "s3_1node_tuning"  1 8 2 "00:25:00"

# 2 węzły (16 procesów x 2 CPU = 32 CPU łącznie) [szac. ~7.5 min]
submit_tuning_group "s3_2nodes_tuning" 2 8 2 "00:25:00"

echo ""
if [ "${DRY_RUN}" -eq 1 ]; then
    echo "Tryb --dry-run zakończony."
else
    echo "Zapisano JobID w: ${ARES_SUBMITTED_JOBS_FILE}"
    echo "Po zakończeniu: python3 scripts/merge_results.py && bash scripts/collect_sacct.sh"
fi
