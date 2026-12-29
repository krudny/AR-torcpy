#!/usr/bin/env bash
# ==============================================================================
# Zbiera statystyki Slurma (sacct) dla zapisanych zadań do results/sacct_summary.csv.
#
# Użycie:
#   bash scripts/collect_sacct.sh                 # czyta JobID z results/submitted_jobs.txt
#   bash scripts/collect_sacct.sh 21957755 21957756   # jawna lista JobID
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# shellcheck disable=SC1091
source "${PROJECT_ROOT}/config/ares.env"
ares_prepare_dirs

OUT_CSV="${ARES_RESULTS_DIR}/sacct_summary.csv"

declare -a JOB_IDS=()
declare -A JOB_TAGS=()

if [ $# -gt 0 ]; then
    for jid in "$@"; do
        JOB_IDS+=("${jid}")
        JOB_TAGS["${jid}"]="manual"
    done
else
    if [ ! -f "${ARES_SUBMITTED_JOBS_FILE}" ]; then
        echo "[ERROR] Brak pliku ${ARES_SUBMITTED_JOBS_FILE} i nie podano JobID jako argumentów." >&2
        echo "Uruchom najpierw zadania (np. smoke_test.sh / run_stage1.sh) albo podaj JobID ręcznie." >&2
        exit 1
    fi
    while IFS=$'\t' read -r _ts jid tag; do
        [ -z "${jid:-}" ] && continue
        [[ "${jid}" == \#* ]] && continue
        if [ -z "${JOB_TAGS[${jid}]+x}" ]; then
            JOB_IDS+=("${jid}")
        fi
        JOB_TAGS["${jid}"]="${tag:-unspecified}"
    done < "${ARES_SUBMITTED_JOBS_FILE}"
fi

if [ "${#JOB_IDS[@]}" -eq 0 ]; then
    echo "[WARN] Brak zapisanych JobID do odpytania w sacct."
    exit 0
fi

if ! command -v sacct >/dev/null 2>&1; then
    echo "[ERROR] Polecenie 'sacct' nie jest dostępne w tym środowisku (uruchom na klastrze Ares)." >&2
    exit 1
fi

JOINED_IDS="$(IFS=,; echo "${JOB_IDS[*]}")"
echo "Pobieram statystyki sacct dla ${#JOB_IDS[@]} zadań: ${JOINED_IDS}"

TMP_OUT="${OUT_CSV}.tmp"
echo "JobID,JobName,State,Elapsed,NNodes,NCPUS,MaxRSS,Tag" > "${TMP_OUT}"

# -X: tylko główne rekordy jobów (bez sub-stepów .batch/.extern), -P: separator '|'
sacct -X -n -P -j "${JOINED_IDS}" -o JobID,JobName,State,Elapsed,NNodes,NCPUS,MaxRSS | \
while IFS='|' read -r jid jname state elapsed nnodes ncpus maxrss _rest; do
    [ -z "${jid:-}" ] && continue
    base_jid="${jid%%.*}"
    tag="${JOB_TAGS[${base_jid}]:-${JOB_TAGS[${jid}]:-}}"
    printf '%s,%s,%s,%s,%s,%s,%s,%s\n' \
        "${jid}" "${jname}" "${state}" "${elapsed}" "${nnodes}" "${ncpus}" "${maxrss}" "${tag}" >> "${TMP_OUT}"
done

mv "${TMP_OUT}" "${OUT_CSV}"

echo ""
echo "Zapisano podsumowanie sacct do: ${OUT_CSV}"
echo "------------------------------------------------------------------"
column -t -s',' "${OUT_CSV}" 2>/dev/null || cat "${OUT_CSV}"
