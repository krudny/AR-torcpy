"""Wspólne funkcje obliczeniowe, obsługa konfiguracji torcpy i bezpieczny zapis CSV.

Wszystkie funkcje zadań (worker functions) znajdują się w tym module na poziomie
top-level, dzięki czemu są bezproblemowo serializowane (pickle) przez:
- torcpy,
- multiprocessing,
- mpi4py.futures (uruchamiane przez `python3 -m mpi4py.futures`).
"""

from __future__ import annotations

import csv
import datetime as _dt
import os
import random
import time
import uuid
from pathlib import Path
from typing import Any, Iterable, Sequence

# Ustandaryzowany schemat CSV (15 wymaganych kolumn + 4 kolumny pomocnicze do analizy)
CSV_FIELDNAMES = [
    "timestamp",
    "job_id",
    "benchmark",
    "library",
    "nodes",
    "mpi_procs",
    "torcpy_workers",
    "torcpy_stealing",
    "chunksize",
    "server_yieldtime",
    "worker_yieldtime",
    "dispatch_time_s",
    "compute_time_s",
    "total_time_s",
    "problem_size",
    # Kolumny pomocnicze
    "repeat",
    "effective_workers",
    "stage",
    "notes",
]


def parse_bool_flag(value: str | int | bool | None, default: bool = False) -> bool:
    """Normalizuje flagi logiczne z CLI/env (0/1, true/false, yes/no)."""
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value != 0
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def detect_job_id() -> str:
    """Zwraca SLURM_JOB_ID lub znacznik lokalny."""
    return os.environ.get("SLURM_JOB_ID", "local")


def detect_nodes(cli_nodes: int | None = None) -> int:
    """Zwraca liczbę węzłów z CLI lub ze zmiennej SLURM_JOB_NUM_NODES."""
    if cli_nodes is not None and cli_nodes > 0:
        return cli_nodes
    env_nodes = os.environ.get("SLURM_JOB_NUM_NODES") or os.environ.get("SLURM_NNODES")
    if env_nodes and env_nodes.isdigit():
        return int(env_nodes)
    return 1


def detect_mpi_size() -> int:
    """Zwraca liczbę procesów MPI z mpi4py lub ze zmiennych środowiskowych OpenMPI/Slurm."""
    try:
        from mpi4py import MPI  # type: ignore

        return int(MPI.COMM_WORLD.Get_size())
    except Exception:
        for var in ("OMPI_COMM_WORLD_SIZE", "PMI_SIZE", "SLURM_NTASKS"):
            val = os.environ.get(var)
            if val and val.isdigit():
                return int(val)
        return 1


def apply_torcpy_stealing(torc_module: Any, stealing_enabled: bool) -> None:
    """Jawnie włącza lub wyłącza work stealing przez API torcpy (oprócz zmiennej env)."""
    if stealing_enabled:
        if hasattr(torc_module, "enable_stealing"):
            torc_module.enable_stealing()
    else:
        if hasattr(torc_module, "disable_stealing"):
            torc_module.disable_stealing()


def default_results_dir() -> Path:
    """Zwraca ścieżkę do katalogu results/raw/."""
    env_raw = os.environ.get("ARES_RAW_RESULTS_DIR")
    if env_raw:
        return Path(env_raw)
    repo_root = Path(__file__).resolve().parent.parent
    return repo_root / "results" / "raw"


def write_result_rows(
    rows: Sequence[dict[str, Any]],
    output_dir: str | Path | None = None,
    file_prefix: str = "run",
) -> Path:
    """Zapisuje wiersze wyników do unikalnego pliku CSV per JobID + wywołanie.

    Dzięki osobnym plikom w results/raw/ równoległe zadania Slurma nigdy się
    nie nadpisują ani nie blokują. Pliki scala skrypt scripts/merge_results.py.
    """
    out_dir = Path(output_dir) if output_dir else default_results_dir()
    out_dir.mkdir(parents=True, exist_ok=True)

    job_id = str(rows[0].get("job_id", detect_job_id())) if rows else detect_job_id()
    uid = uuid.uuid4().hex[:8]
    safe_prefix = "".join(c if (c.isalnum() or c in "-_") else "_" for c in file_prefix)
    out_path = out_dir / f"job_{job_id}_{safe_prefix}_{uid}.csv"

    tmp_path = out_path.with_suffix(".csv.tmp")
    with tmp_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            full_row = {k: row.get(k, "") for k in CSV_FIELDNAMES}
            writer.writerow(full_row)
    os.replace(tmp_path, out_path)
    return out_path


def make_result_row(
    *,
    benchmark: str,
    library: str,
    nodes: int,
    mpi_procs: int,
    torcpy_workers: int,
    torcpy_stealing: int,
    chunksize: int,
    server_yieldtime: float,
    worker_yieldtime: float,
    dispatch_time_s: float,
    compute_time_s: float,
    total_time_s: float,
    problem_size: str,
    repeat: int,
    effective_workers: int,
    stage: str = "",
    notes: str = "",
) -> dict[str, Any]:
    """Buduje ustandaryzowany wiersz wynikowy."""
    return {
        "timestamp": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "job_id": detect_job_id(),
        "benchmark": benchmark,
        "library": library,
        "nodes": int(nodes),
        "mpi_procs": int(mpi_procs),
        "torcpy_workers": int(torcpy_workers),
        "torcpy_stealing": int(torcpy_stealing),
        "chunksize": int(chunksize),
        "server_yieldtime": f"{float(server_yieldtime):g}",
        "worker_yieldtime": f"{float(worker_yieldtime):g}",
        "dispatch_time_s": f"{float(dispatch_time_s):.6f}",
        "compute_time_s": f"{float(compute_time_s):.6f}",
        "total_time_s": f"{float(total_time_s):.6f}",
        "problem_size": str(problem_size),
        "repeat": int(repeat),
        "effective_workers": int(effective_workers),
        "stage": stage or os.environ.get("BENCH_STAGE", "manual"),
        "notes": notes,
    }


# ==============================================================================
# Benchmark 1: nierówny map (czysto CPU-bound, deterministyczny, bez time.sleep)
# ==============================================================================


def generate_uneven_workload(
    n_tasks: int,
    base_work: int,
    profile: str = "skewed",
    seed: int = 42,
) -> list[tuple[int, int]]:
    """Generuje listę par (work_units, task_id) o silnie zróżnicowanym czasie CPU.

    Profile:
    - 'skewed' (domyślny): ~10% bardzo ciężkich zadań (28x), ~20% średnich (5x),
      ~70% lekkich (1x), z częściowym klastrowaniem i deterministyczną wariancją,
      dzięki czemu statyczny round-robin bez work stealingu wpada w nierównomierność.
    - 'bimodal': pierwsze 25% zadań ciężkie (20x), reszta lekkie (1x).
    - 'graded': rosnące kwadratowo obciążenie od 1x do 25x.
    """
    rng = random.Random(seed)
    items: list[tuple[int, int]] = []

    if profile == "bimodal":
        heavy_count = max(1, n_tasks // 4)
        for i in range(n_tasks):
            mult = 20 if i < heavy_count else 1
            items.append((base_work * mult, i))
        return items

    if profile == "graded":
        for i in range(n_tasks):
            frac = i / max(1, n_tasks - 1)
            mult = 1.0 + 24.0 * (frac * frac)
            items.append((max(100, int(base_work * mult)), i))
        return items

    # Domyślny profil 'skewed': mieszanka ciężkich outlierów + skupiska obciążenia
    n_heavy = max(1, int(round(0.10 * n_tasks)))
    n_medium = max(1, int(round(0.20 * n_tasks)))
    n_light = max(0, n_tasks - n_heavy - n_medium)

    multipliers = [28] * n_heavy + [5] * n_medium + [1] * n_light
    rng.shuffle(multipliers)

    # Wzmocnij efekt nierównowagi round-robin: przesuń połowę najcięższych zadań
    # w stronę indeksów co 4/8, zachowując przy tym losowy szum dla dowolnego P.
    heavy_positions = [idx for idx, m in enumerate(multipliers) if m == 28]
    light_even_positions = [
        idx for idx, m in enumerate(multipliers) if m == 1 and (idx % 4 == 0)
    ]
    swap_count = min(len(heavy_positions) // 2, len(light_even_positions))
    for k in range(swap_count):
        h_idx = heavy_positions[k]
        l_idx = light_even_positions[k]
        multipliers[h_idx], multipliers[l_idx] = multipliers[l_idx], multipliers[h_idx]

    for i, mult in enumerate(multipliers):
        jitter = rng.uniform(0.90, 1.10)
        units = max(100, int(base_work * mult * jitter))
        items.append((units, i))
    return items


def uneven_work_item(work_units: int, seed_val: int) -> int:
    """Deterministyczne zadanie CPU-bound (arytmetyka całkowita i zmiennoprzecinkowa)."""
    acc = (seed_val * 2654435761 + 17) & 0xFFFFFFFF
    x = 1.0001 + (seed_val % 97) * 1e-4
    for i in range(work_units):
        acc = ((acc * 1664525 + 1013904223) ^ i) & 0xFFFFFFFF
        x = x * 1.0000003 + 0.0000007
        if x > 1000.0:
            x -= 999.0
    return acc ^ int(x * 1000.0)


def uneven_work_chunk(chunk: Sequence[tuple[int, int]]) -> int:
    """Wykonuje porcję (chunk) zadań nierównego map i zwraca skróconą sumę kontrolną."""
    checksum = 0
    for work_units, seed_val in chunk:
        checksum ^= uneven_work_item(work_units, seed_val)
    return checksum


def chunk_sequence(seq: Sequence[Any], chunksize: int) -> list[list[Any]]:
    """Dzieli sekwencję na porcje o maksymalnej długości chunksize."""
    step = max(1, int(chunksize))
    return [list(seq[i : i + step]) for i in range(0, len(seq), step)]


# ==============================================================================
# Benchmark 2: rekurencyjny Fibonacci (Listing 1 z artykułu torcpy)
# ==============================================================================


def fib_iter(n: int) -> int:
    """Szybka wersja iteracyjna O(n) wyłącznie do weryfikacji poprawności wyniku."""
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def fib_seq(n: int) -> int:
    """Klasyczny rekurencyjny Fibonacci (wykonywany poniżej progu odcięcia cutoff)."""
    if n < 2:
        return n
    return fib_seq(n - 1) + fib_seq(n - 2)


def expand_fib_leaves(n: int, cutoff: int) -> list[int]:
    """Rozwija górną część drzewa rekurencji do progu cutoff.

    Używane dla bibliotek bez natywnego zagnieżdżania zadań (multiprocessing,
    mpi4py.futures) jako 1-poziomowy baseline porównawczy.
    """
    if n < 2 or n <= cutoff:
        return [n]
    leaves: list[int] = []
    stack = [n]
    while stack:
        curr = stack.pop()
        if curr < 2 or curr <= cutoff:
            leaves.append(curr)
        else:
            stack.append(curr - 1)
            stack.append(curr - 2)
    return leaves


def fib_chunk_seq(leaf_ns: Sequence[int]) -> int:
    """Oblicza sumę wartości fib_seq(k) dla porcji liści drzewa rekurencji."""
    total = 0
    for k in leaf_ns:
        total += fib_seq(k)
    return total


def fib_torc_nested(n: int, cutoff: int) -> tuple[int, float, float]:
    """Zagnieżdżony równoległy Fibonacci w torcpy (Listing 1 z artykułu SoftwareX 2020).

    Zwraca trójkę (fib(n), critical_path_dispatch_s, total_leaf_cpu_s):
    - critical_path_dispatch_s: czas wywołań `torc.submit` wzdłuż ścieżki krytycznej,
    - total_leaf_cpu_s: suma czystego czasu obliczeń liści `fib_seq` (pomaga odróżnić
      rzeczywistą pracę CPU od narzutu `torc.wait()` / kradzieży / `yieldtime`).
    """
    if n < 2:
        return n, 0.0, 0.0
    if n <= cutoff:
        t_leaf0 = time.perf_counter()
        val = fib_seq(n)
        return val, 0.0, time.perf_counter() - t_leaf0

    import torcpy as torc  # type: ignore

    t_sub0 = time.perf_counter()
    task1 = torc.submit(fib_torc_nested, n - 1, cutoff)
    task2 = torc.submit(fib_torc_nested, n - 2, cutoff)
    local_dispatch = time.perf_counter() - t_sub0

    torc.wait()

    val1, disp1, leaf1 = task1.result()
    val2, disp2, leaf2 = task2.result()
    return val1 + val2, local_dispatch + max(disp1, disp2), leaf1 + leaf2
