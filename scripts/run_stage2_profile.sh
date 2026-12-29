#!/usr/bin/env bash
# ==============================================================================
# ETAP 2: Profilowanie wybranych biegów torcpy na klastrze Ares.
# Próbuje uruchomić `py-spy record` (flamegraph SVG + speedscope JSON) dla rank 0.
# Jeśli na węzłach Aresa `py-spy` jest blokowany przez uprawnienia `ptrace`,
# skrypt automatycznie przełącza się na wbudowany `cProfile` i generuje raport
# tekstowy (top 40 funkcji wg cumtime i tottime) w results/profiles/.
#
# Uruchomienie:
#   sbatch scripts/run_stage2_profile.sh
# ==============================================================================
#SBATCH -J s2_torcpy_profile
#SBATCH -A plgar2026-cpu
#SBATCH -p plgrid
#SBATCH -N 2
#SBATCH --ntasks-per-node=4
#SBATCH --cpus-per-task=2
#SBATCH --time=00:15:00
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err

set -euo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}}"
export PROJECT_ROOT

# shellcheck disable=SC1091
source "${PROJECT_ROOT}/config/ares.env"
ares_prepare_dirs
ares_load_env

export BENCH_STAGE="stage2"
export SLURM_CPU_BIND=none
export TORCPY_WORKERS="${TORCPY_WORKERS:-1}"
export TORCPY_STEALING="$(ares_bool_stealing "${TORCPY_STEALING:-1}")"
export TORCPY_SERVER_YIELDTIME="${TORCPY_SERVER_YIELDTIME:-0.01}"
export TORCPY_WORKER_YIELDTIME="${TORCPY_WORKER_YIELDTIME:-0.01}"

JOB_TAG="${SLURM_JOB_ID:-local}"
NODES="${SLURM_JOB_NUM_NODES:-2}"
MPI_PROCS="${SLURM_NTASKS:-8}"

if [ -n "${SLURM_JOB_ID:-}" ] && ! grep -qF $'\t'"${SLURM_JOB_ID}"$'\t' "${ARES_SUBMITTED_JOBS_FILE}" 2>/dev/null; then
    ares_record_job "${SLURM_JOB_ID}" "s2_torcpy_profile"
fi

cd "${PROJECT_ROOT}"

echo "=================================================================="
echo "ETAP 2 PROFILING | JobID=${JOB_TAG} | Nodes=${NODES} | MPI=${MPI_PROCS}"
echo "Katalog wyjściowy: ${ARES_PROFILES_DIR}"
echo "=================================================================="

# 1) Test możliwości uruchomienia py-spy na węźle obliczeniowym (ptrace check)
PROFILER_MODE="cprofile"
if command -v py-spy >/dev/null 2>&1; then
    PROBE_SVG="$(mktemp --suffix=.svg)"
    if py-spy record --rate 50 --output "${PROBE_SVG}" -- python3 -c "sum(i*i for i in range(400000))" >/dev/null 2>&1 && [ -s "${PROBE_SVG}" ]; then
        PROFILER_MODE="pyspy"
        echo "[INFO] py-spy działa na węźle obliczeniowym — używam py-spy (flamegraph SVG)."
    else
        echo "[WARN] py-spy zablokowany na węźle (najpewniej ograniczenie ptrace/yama)."
        echo "[WARN] Automatyczny fallback na cProfile."
    fi
    rm -f "${PROBE_SVG}"
else
    echo "[WARN] Brak binarnego py-spy w PATH — automatyczny fallback na cProfile."
fi

# 2) Tymczasowy wrapper: profiluje rank 0 (koordynator + worker + wątek serwera),
#    a pozostałe procesy MPI uruchamia standardowo bez narzutu profilera.
WRAPPER="$(mktemp)"
trap 'rm -f "${WRAPPER}"' EXIT

cat <<'EOF' > "${WRAPPER}"
#!/usr/bin/env bash
set -euo pipefail
RANK="${OMPI_COMM_WORLD_RANK:-${PMI_RANK:-${SLURM_PROCID:-0}}}"
MODE="${PROFILE_MODE}"
OUT_BASE="${PROFILE_OUT_BASE}"

if [ "${RANK}" = "0" ]; then
    if [ "${MODE}" = "pyspy" ]; then
        exec py-spy record --rate 100 --threads --format flamegraph \
            --output "${OUT_BASE}_pyspy_rank0.svg" -- python3 "$@"
    else
        exec python3 -m cProfile -o "${OUT_BASE}_cprofile_rank0.prof" "$@"
    fi
else
    exec python3 "$@"
fi
EOF
chmod +x "${WRAPPER}"

summarize_cprofile() {
    local prof_file="$1"
    local txt_file="$2"
    python3 - "${prof_file}" "${txt_file}" <<'PY'
import pstats
import sys

prof_path, txt_path = sys.argv[1], sys.argv[2]
with open(txt_path, "w", encoding="utf-8") as fh:
    fh.write("=== TOP 40 FUNKCJI WG CUMULATIVE TIME ===\n")
    st = pstats.Stats(prof_path, stream=fh)
    st.strip_dirs().sort_stats("cumulative").print_stats(40)
    fh.write("\n=== TOP 40 FUNKCJI WG TOTAL (SELF) TIME ===\n")
    st.sort_stats("tottime").print_stats(40)
print(f"Zapisano raport cProfile: {txt_path}")
PY
}

run_profiled_benchmark() {
    local label="$1"
    shift
    export PROFILE_MODE="${PROFILER_MODE}"
    export PROFILE_OUT_BASE="${ARES_PROFILES_DIR}/${label}_job${JOB_TAG}"

    echo ""
    echo ">>> Profilowanie [${label}] (tryb: ${PROFILER_MODE}) ..."
    mpirun -n "${MPI_PROCS}" --map-by node --bind-to none \
        -x PROFILE_MODE \
        -x PROFILE_OUT_BASE \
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
        "${WRAPPER}" "$@"

    if [ "${PROFILER_MODE}" = "pyspy" ]; then
        echo "Zapisano flamegraph py-spy: ${PROFILE_OUT_BASE}_pyspy_rank0.svg"
    else
        summarize_cprofile "${PROFILE_OUT_BASE}_cprofile_rank0.prof" "${PROFILE_OUT_BASE}_cprofile_rank0.txt"
    fi
}

# Profilowanie Benchmarku 1: nierówny map
run_profiled_benchmark "uneven_map_P${MPI_PROCS}_steal1" \
    benchmarks/bench_uneven_map.py \
    --library torcpy --nodes "${NODES}" \
    --tasks "${DEFAULT_UNEVEN_TASKS}" --base-work "${DEFAULT_UNEVEN_BASE_WORK}" \
    --chunksize 1 --stealing 1 --repeats 1 --stage stage2 --notes "profile_${PROFILER_MODE}"

# Profilowanie Benchmarku 2: rekurencyjny Fibonacci
run_profiled_benchmark "fibonacci_P${MPI_PROCS}_steal1" \
    benchmarks/bench_fibonacci.py \
    --library torcpy --nodes "${NODES}" \
    --n "${DEFAULT_FIB_N}" --cutoff "${DEFAULT_FIB_CUTOFF}" \
    --stealing 1 --repeats 1 --stage stage2 --notes "profile_${PROFILER_MODE}"

echo ""
echo "Profilowanie ETAPU 2 zakończone! Pliki w: ${ARES_PROFILES_DIR}"
ls -lh "${ARES_PROFILES_DIR}"
