#!/usr/bin/env bash
# ==============================================================================
# Orkiestrator ETAPU 1 (główne benchmarki skalowania i porównania bibliotek).
# Grupuje warianty o tej samej geometrii zasobów w zaledwie 6 jobów Slurma,
# aby ograniczyć czas oczekiwania w kolejce na klastrze Ares.
#
# Użycie:
#   bash scripts/run_stage1.sh                 # wysyła wszystkie 6 jobów (3 powtórzenia)
#   bash scripts/run_stage1.sh --dry-run       # podgląd komend sbatch bez wysyłania
#   bash scripts/run_stage1.sh --repeats 5     # zmiana liczby powtórzeń
#   bash scripts/run_stage1.sh --only s1_2nodes_torcpy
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
            echo "Użycie: bash scripts/run_stage1.sh [--dry-run] [--repeats N] [--only TAG]"
            echo "Dostępne tagi:"
            echo "  s1_1node_baseline_mp"
            echo "  s1_1node_torcpy_w1"
            echo "  s1_1node_torcpy_threads"
            echo "  s1_2nodes_torcpy"
            echo "  s1_1node_mpi4py_futures"
            echo "  s1_2nodes_mpi4py_futures"
            exit 0
            ;;
        *)
            echo "[ERROR] Nieznana opcja: $1" >&2
            exit 1
            ;;
    esac
done

submit_group() {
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

echo "=== ETAP 1: wysyłanie zgrupowanych zadań benchmarkowych (repeats=${REPEATS}) ==="

# 1. 1 węzeł: sekwencyjny baseline T_1 + multiprocessing (1..16 procesów + chunksize) [szac. ~5 min]
submit_group "s1_1node_baseline_mp"      1 1  16 "00:15:00"

# 2. 1 węzeł: torcpy (P=1..16, WORKERS=1 => 2 CPU/proces: worker + serwer, stealing 0/1, chunksize) [szac. ~9 min]
submit_group "s1_1node_torcpy_w1"        1 16 2  "00:25:00"

# 3. 1 węzeł: torcpy wątki vs procesy (P=1,2,4 x WORKERS=1,2,4 => 5 CPU/proces: do 4 workerów + serwer) [szac. ~9.5 min]
submit_group "s1_1node_torcpy_threads"   1 4  5  "00:25:00"

# 4. 2 węzły: torcpy (P=2,4,8,16 x stealing 0/1, chunksize, oraz hybrydowo WORKERS=2 => 3 CPU/proces) [szac. ~9 min]
submit_group "s1_2nodes_torcpy"          2 8  3  "00:25:00"

# 5. 1 węzeł: mpi4py.futures (P=2,3,5,9,17 => W=1,2,4,8,16 workerów + 1 master) [szac. ~4 min]
submit_group "s1_1node_mpi4py_futures"   1 17 1  "00:15:00"

# 6. 2 węzły: mpi4py.futures (P=3,5,9,17 => W=2,4,8,16 workerów + 1 master na 2 węzłach) [szac. ~2.5 min]
submit_group "s1_2nodes_mpi4py_futures"  2 9  1  "00:15:00"

echo ""
if [ "${DRY_RUN}" -eq 1 ]; then
    echo "Tryb --dry-run zakończony. Usuń flagę --dry-run, aby wysłać zadania do Slurma."
else
    echo "Zapisano JobID w: ${ARES_SUBMITTED_JOBS_FILE}"
    echo "Sprawdź kolejkę:  squeue -u \$USER"
    echo "Po zakończeniu:   python3 scripts/merge_results.py && bash scripts/collect_sacct.sh"
fi
