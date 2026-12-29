#!/usr/bin/env bash
# ==============================================================================
# Wewnętrzny worker wsadowy (uruchamiany przez run_stage1.sh i run_stage3_tuning.sh).
# Grupuje warianty o tej samej geometrii zasobów w jednej alokacji Slurma, aby
# zminimalizować czas oczekiwania w kolejce na Aresie.
# ==============================================================================

set -euo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}}"
export PROJECT_ROOT

# shellcheck disable=SC1091
source "${PROJECT_ROOT}/config/ares.env"
ares_prepare_dirs
ares_load_env

BATCH_MODE="${BATCH_MODE:?Wymagana zmienna BATCH_MODE}"
REPEATS="${REPEATS:-${DEFAULT_REPEATS}}"
UNEVEN_TASKS="${UNEVEN_TASKS:-${DEFAULT_UNEVEN_TASKS}}"
UNEVEN_BASE_WORK="${UNEVEN_BASE_WORK:-${DEFAULT_UNEVEN_BASE_WORK}}"
FIB_N="${FIB_N:-${DEFAULT_FIB_N}}"
FIB_CUTOFF="${FIB_CUTOFF:-${DEFAULT_FIB_CUTOFF}}"
NODES="${SLURM_JOB_NUM_NODES:-1}"
export SLURM_CPU_BIND=none

cd "${PROJECT_ROOT}"

echo "=================================================================="
echo "BATCH RUNNER | Mode=${BATCH_MODE} | JobID=${SLURM_JOB_ID:-local}"
echo "Nodes=${NODES} (${SLURM_JOB_NODELIST:-localhost}) | NTASKS=${SLURM_NTASKS:-1} | CPUs/task=${SLURM_CPUS_PER_TASK:-1}"
echo "Repeats=${REPEATS} | uneven=(tasks=${UNEVEN_TASKS}, base=${UNEVEN_BASE_WORK}) | fib=(n=${FIB_N}, cutoff=${FIB_CUTOFF})"
echo "=================================================================="

run_torcpy() {
    local np="$1"
    local workers="$2"
    local stealing="$3"
    local server_yt="$4"
    local worker_yt="$5"
    local script="$6"
    shift 6

    export TORCPY_WORKERS="${workers}"
    export TORCPY_STEALING="$(ares_bool_stealing "${stealing}")"
    export TORCPY_SERVER_YIELDTIME="${server_yt}"
    export TORCPY_WORKER_YIELDTIME="${worker_yt}"

    local map_args=(--bind-to none)
    if [ "${NODES}" -gt 1 ]; then
        map_args=(--map-by node --bind-to none)
    fi

    echo ""
    echo ">>> [torcpy] N=${NODES} P=${np} W=${workers} steal=${stealing} sy=${server_yt} wy=${worker_yt} | ${script} $*"
    mpirun -n "${np}" "${map_args[@]}" \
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
        python3 "${script}" \
        --library torcpy \
        --nodes "${NODES}" \
        --stealing "${stealing}" \
        --repeats "${REPEATS}" \
        "$@"
}

run_mpi4py_futures() {
    local np="$1"
    local script="$2"
    shift 2

    if [ "${np}" -lt 2 ]; then
        echo "[ERROR] mpi4py.futures wymaga np >= 2 (1 master + >=1 worker)" >&2
        exit 1
    fi

    local map_args=(--bind-to none)
    if [ "${NODES}" -gt 1 ]; then
        map_args=(--map-by node --bind-to none)
    fi

    echo ""
    echo ">>> [mpi4py.futures] N=${NODES} P=${np} (workers=$((np - 1))) | ${script} $*"
    mpirun -n "${np}" "${map_args[@]}" \
        -x BENCH_STAGE \
        -x ARES_RAW_RESULTS_DIR \
        -x PYTHONPATH \
        -x OMP_NUM_THREADS \
        -x OPENBLAS_NUM_THREADS \
        -x MKL_NUM_THREADS \
        python3 -m mpi4py.futures "${script}" \
        --library mpi4py_futures \
        --nodes "${NODES}" \
        --repeats "${REPEATS}" \
        "$@"
}

case "${BATCH_MODE}" in
    # ------------------------------------------------------------------
    # ETAP 1: 1 węzeł — czysty baseline sekwencyjny T_1 + multiprocessing
    # ------------------------------------------------------------------
    s1_1node_baseline_mp)
        export BENCH_STAGE="stage1"

        echo ">>> [sequential] Baseline T_1 dla obu benchmarków"
        python3 benchmarks/bench_uneven_map.py \
            --library sequential --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
            --chunksize 1 --repeats "${REPEATS}" --stage stage1 --notes "baseline_T1"
        python3 benchmarks/bench_fibonacci.py \
            --library sequential --n "${FIB_N}" --cutoff "${FIB_CUTOFF}" \
            --repeats "${REPEATS}" --stage stage1 --notes "baseline_T1"

        for w in 1 2 4 8 16; do
            echo ""
            echo ">>> [multiprocessing] workers=${w}"
            python3 benchmarks/bench_uneven_map.py \
                --library multiprocessing --workers "${w}" \
                --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                --chunksize 1 --repeats "${REPEATS}" --stage stage1
            python3 benchmarks/bench_fibonacci.py \
                --library multiprocessing --workers "${w}" \
                --n "${FIB_N}" --cutoff "${FIB_CUTOFF}" \
                --repeats "${REPEATS}" --stage stage1
        done

        # Wpływ chunksize dla multiprocessing (8 workerów)
        for ch in 4 16; do
            python3 benchmarks/bench_uneven_map.py \
                --library multiprocessing --workers 8 \
                --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                --chunksize "${ch}" --repeats "${REPEATS}" --stage stage1 --notes "chunk_sweep"
        done
        ;;

    # ------------------------------------------------------------------
    # ETAP 1: 1 węzeł — torcpy skalowanie po procesach MPI (WORKERS=1) + stealing + chunksize
    # ------------------------------------------------------------------
    s1_1node_torcpy_w1)
        export BENCH_STAGE="stage1"

        for np in 1 2 4 8 16; do
            for steal in 0 1; do
                run_torcpy "${np}" 1 "${steal}" 0.01 0.01 benchmarks/bench_uneven_map.py \
                    --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                    --chunksize 1 --stage stage1
                run_torcpy "${np}" 1 "${steal}" 0.01 0.01 benchmarks/bench_fibonacci.py \
                    --n "${FIB_N}" --cutoff "${FIB_CUTOFF}" --stage stage1
            done
        done

        # Test chunksize na 1 węźle (8 procesów, stealing 0 i 1)
        for ch in 4 16; do
            for steal in 0 1; do
                run_torcpy 8 1 "${steal}" 0.01 0.01 benchmarks/bench_uneven_map.py \
                    --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                    --chunksize "${ch}" --stage stage1 --notes "chunk_sweep"
            done
        done
        ;;

    # ------------------------------------------------------------------
    # ETAP 1: 1 węzeł — wpływ TORCPY_WORKERS (wątki vs procesy, efekt GIL)
    # Alokacja: --ntasks=4 --cpus-per-task=5 (do 4 workerów + 1 serwer na proces)
    # ------------------------------------------------------------------
    s1_1node_torcpy_threads)
        export BENCH_STAGE="stage1"

        for np in 1 2 4; do
            for w in 1 2 4; do
                run_torcpy "${np}" "${w}" 1 0.01 0.01 benchmarks/bench_uneven_map.py \
                    --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                    --chunksize 1 --stage stage1 --notes "workers_sweep"
                run_torcpy "${np}" "${w}" 1 0.01 0.01 benchmarks/bench_fibonacci.py \
                    --n "${FIB_N}" --cutoff "${FIB_CUTOFF}" \
                    --stage stage1 --notes "workers_sweep"
            done
        done
        ;;

    # ------------------------------------------------------------------
    # ETAP 1: 2 węzły — torcpy skalowanie, stealing, chunksize i tryb hybrydowy W=2
    # Alokacja: -N 2 --ntasks-per-node=8 --cpus-per-task=3 (do 2 workerów + 1 serwer)
    # ------------------------------------------------------------------
    s1_2nodes_torcpy)
        export BENCH_STAGE="stage1"

        for np in 2 4 8 16; do
            for steal in 0 1; do
                run_torcpy "${np}" 1 "${steal}" 0.01 0.01 benchmarks/bench_uneven_map.py \
                    --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                    --chunksize 1 --stage stage1
                run_torcpy "${np}" 1 "${steal}" 0.01 0.01 benchmarks/bench_fibonacci.py \
                    --n "${FIB_N}" --cutoff "${FIB_CUTOFF}" --stage stage1
            done
        done

        # Wpływ chunksize na 2 węzłach (P=8 i P=16)
        for np in 8 16; do
            for ch in 4 16; do
                for steal in 0 1; do
                    run_torcpy "${np}" 1 "${steal}" 0.01 0.01 benchmarks/bench_uneven_map.py \
                        --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                        --chunksize "${ch}" --stage stage1 --notes "chunk_sweep"
                done
            done
        done

        # Hybrydowo na 2 węzłach: TORCPY_WORKERS=2 (P=4 -> 8 workerów, P=8 -> 16 workerów)
        for np in 4 8; do
            run_torcpy "${np}" 2 1 0.01 0.01 benchmarks/bench_uneven_map.py \
                --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                --chunksize 1 --stage stage1 --notes "workers_sweep_2nodes"
            run_torcpy "${np}" 2 1 0.01 0.01 benchmarks/bench_fibonacci.py \
                --n "${FIB_N}" --cutoff "${FIB_CUTOFF}" \
                --stage stage1 --notes "workers_sweep_2nodes"
        done
        ;;

    # ------------------------------------------------------------------
    # ETAP 1: 1 węzeł — mpi4py.futures (1 master + W workerów => P = W + 1)
    # ------------------------------------------------------------------
    s1_1node_mpi4py_futures)
        export BENCH_STAGE="stage1"

        # P = 2, 3, 5, 9, 17 odpowiada W = 1, 2, 4, 8, 16 workerów obliczeniowych
        for np in 2 3 5 9 17; do
            run_mpi4py_futures "${np}" benchmarks/bench_uneven_map.py \
                --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                --chunksize 1 --stage stage1
            run_mpi4py_futures "${np}" benchmarks/bench_fibonacci.py \
                --n "${FIB_N}" --cutoff "${FIB_CUTOFF}" \
                --chunksize 1 --stage stage1
        done
        ;;

    # ------------------------------------------------------------------
    # ETAP 1: 2 węzły — mpi4py.futures (1 master + W workerów => P = W + 1)
    # ------------------------------------------------------------------
    s1_2nodes_mpi4py_futures)
        export BENCH_STAGE="stage1"

        # P = 3, 5, 9, 17 odpowiada W = 2, 4, 8, 16 workerów obliczeniowych na 2 węzłach
        for np in 3 5 9 17; do
            run_mpi4py_futures "${np}" benchmarks/bench_uneven_map.py \
                --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                --chunksize 1 --stage stage1
            run_mpi4py_futures "${np}" benchmarks/bench_fibonacci.py \
                --n "${FIB_N}" --cutoff "${FIB_CUTOFF}" \
                --chunksize 1 --stage stage1
        done
        ;;

    # ------------------------------------------------------------------
    # ETAP 3: strojenie parametrów torcpy (domyślne vs siatka chunksize + yieldtime)
    # ------------------------------------------------------------------
    s3_1node_tuning|s3_2nodes_tuning)
        export BENCH_STAGE="stage3"

        if [ "${BATCH_MODE}" = "s3_1node_tuning" ]; then
            NP_LIST=(4 8)
            GRID_NP=8
        else
            NP_LIST=(8 16)
            GRID_NP=16
        fi

        # 1) Ustawienia domyślne torcpy: stealing=0, chunksize=1, yieldtime=0.01/0.01
        for np in "${NP_LIST[@]}"; do
            run_torcpy "${np}" 1 0 0.01 0.01 benchmarks/bench_uneven_map.py \
                --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                --chunksize 1 --stage stage3 --notes "default"
            run_torcpy "${np}" 1 0 0.01 0.01 benchmarks/bench_fibonacci.py \
                --n "${FIB_N}" --cutoff "${FIB_CUTOFF}" \
                --stage stage3 --notes "default"
        done

        # 2) Siatka strojenia dla uneven_map: chunksize x (server_yieldtime, worker_yieldtime) przy stealing=1
        YIELD_PAIRS=("0.01:0.01" "0.001:0.001" "0.0001:0.0001" "0.001:0.005" "0.05:0.05")
        for pair in "${YIELD_PAIRS[@]}"; do
            sy="${pair%%:*}"
            wy="${pair##*:}"
            for ch in 1 2 4 8 16; do
                run_torcpy "${GRID_NP}" 1 1 "${sy}" "${wy}" benchmarks/bench_uneven_map.py \
                    --tasks "${UNEVEN_TASKS}" --base-work "${UNEVEN_BASE_WORK}" \
                    --chunksize "${ch}" --stage stage3 --notes "tuned_candidate"
            done
        done

        # 3) Siatka strojenia dla Fibonacciego: (server_yieldtime, worker_yieldtime) przy stealing=1
        for np in "${NP_LIST[@]}"; do
            for pair in "${YIELD_PAIRS[@]}"; do
                sy="${pair%%:*}"
                wy="${pair##*:}"
                run_torcpy "${np}" 1 1 "${sy}" "${wy}" benchmarks/bench_fibonacci.py \
                    --n "${FIB_N}" --cutoff "${FIB_CUTOFF}" \
                    --stage stage3 --notes "tuned_candidate"
            done
        done
        ;;

    *)
        echo "[ERROR] Nieznany BATCH_MODE: ${BATCH_MODE}" >&2
        exit 1
        ;;
esac

echo ""
echo "=== Zakończono BATCH_MODE=${BATCH_MODE} (JobID=${SLURM_JOB_ID:-local}) ==="
