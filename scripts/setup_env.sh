#!/usr/bin/env bash
# ==============================================================================
# Jednorazowy skrypt przygotowujący środowisko wirtualne (.venv) na klastrze Ares.
# Uruchom na węźle dostępowym Aresa z katalogu głównego repozytorium:
#   bash scripts/setup_env.sh
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# shellcheck disable=SC1091
source "${PROJECT_ROOT}/config/ares.env"

echo "=== [1/5] Czyszczenie Condy i ładowanie modułu ${ARES_MPI_MODULE} ==="
ares_load_modules
ares_prepare_dirs

echo "Python: $(command -v python3) ($(python3 --version))"
echo "mpirun: $(command -v mpirun)"

echo "=== [2/5] Tworzenie venv (--system-site-packages) w ${ARES_VENV_DIR} ==="
if [ -d "${ARES_VENV_DIR}" ]; then
    echo "Istniejący katalog ${ARES_VENV_DIR} — aktualizuję środowisko bez kasowania."
    echo "(Aby utworzyć od zera, uruchom: rm -rf '${ARES_VENV_DIR}' && bash scripts/setup_env.sh)"
else
    python3 -m venv --system-site-packages "${ARES_VENV_DIR}"
fi

ares_activate_venv

echo "=== [3/5] Weryfikacja klastrowego mpi4py przed instalacją pakietów ==="
python3 - <<'PY'
import mpi4py
from mpi4py import MPI
print(f"mpi4py version: {mpi4py.__version__}")
print(f"mpi4py file:    {mpi4py.__file__}")
print(f"MPI library:    {MPI.Get_library_version().splitlines()[0]}")
PY

echo "=== [4/5] Instalacja torcpy (bez nadpisywania mpi4py) oraz narzędzi profilowania/analizy ==="
# Zależności runtime torcpy (bez mpi4py — pochodzi z modułu klastrowego) + profiling + wykresy.
# Uwaga: cma i pytest z setup.py torcpy są używane wyłącznie przez przykłady/testy torcpy,
# więc nie są wymagane przez nasze benchmarki (pip może jedynie wypisać o nich informację).
python3 -m pip install --upgrade pip setuptools wheel
python3 -m pip install termcolor coloredlogs humanfriendly py-spy pandas matplotlib

# Instalacja archiwalnego IBM/torc_py z --no-deps, aby pip NIE kompilował ani nie nadpisywał mpi4py
TORCPY_TMP="$(mktemp -d)"
trap 'rm -rf "${TORCPY_TMP}"' EXIT

echo "Klonuję https://github.com/IBM/torc_py.git ..."
git clone --depth 1 https://github.com/IBM/torc_py.git "${TORCPY_TMP}/torc_py"
python3 -m pip install --no-deps --no-build-isolation "${TORCPY_TMP}/torc_py"

echo "=== [5/5] Test importu torcpy, mpi4py i narzędzi ==="
python3 - <<'PY'
import os
import sys
import mpi4py
import torcpy as torc
import pandas
import matplotlib

venv_dir = os.path.realpath(os.environ.get("ARES_VENV_DIR", ""))
mpi4py_path = os.path.realpath(mpi4py.__file__)

print("OK: Python     =", sys.version.split()[0])
print("OK: mpi4py     =", mpi4py.__version__, "->", mpi4py_path)
print("OK: torcpy     =", getattr(torc, "__version__", "0.1.x"), "->", os.path.realpath(torc.__file__))
print("OK: pandas     =", pandas.__version__)
print("OK: matplotlib =", matplotlib.__version__)

# Upewnij się, że mpi4py pochodzi z modułu klastrowego, a nie z .venv
if venv_dir and mpi4py_path.startswith(venv_dir):
    raise SystemExit(
        f"BŁĄD: mpi4py zostało zainstalowane w venv ({mpi4py_path}) zamiast klastrowego modułu!"
    )

for attr in ("start", "map", "submit", "wait"):
    if not hasattr(torc, attr):
        raise SystemExit(f"BŁĄD: torcpy nie posiada oczekiwanego atrybutu '{attr}'")
print("OK: podstawowe API torcpy (start/map/submit/wait) zweryfikowane.")
PY

if command -v py-spy >/dev/null 2>&1; then
    echo "OK: py-spy     = $(py-spy --version)"
else
    echo "[WARN] Nie znaleziono py-spy w PATH — profilowanie użyje fallbacku cProfile."
fi

echo ""
echo "Środowisko gotowe! Kolejny krok: sbatch scripts/smoke_test.sh"
