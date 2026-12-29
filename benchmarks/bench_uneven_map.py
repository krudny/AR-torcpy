#!/usr/bin/env python3
"""Benchmark 1: nierówny map (CPU-bound, deterministyczny, bez time.sleep).

Obsługiwane biblioteki (`--library`):
- sequential      : czysty bieg sekwencyjny T_1 (1 rdzeń, punkt odniesienia do speedupu)
- torcpy          : uruchamiane przez `mpirun -n P python3 benchmarks/bench_uneven_map.py ...`
- multiprocessing : standard Pythona (1 węzeł, `--workers W`)
- mpi4py_futures  : uruchamiane przez `mpirun -n P python3 -m mpi4py.futures benchmarks/bench_uneven_map.py ...`
                    (uwaga: P >= 2, bo rank 0 jest masterem i nie wykonuje obliczeń)

Mierzy osobno:
- dispatch_time_s : czas podziału na chunki i zlecenia (submit / apply_async)
- compute_time_s  : czas oczekiwania i obliczeń do zebrania wszystkich wyników
- total_time_s    : łączny czas ścienny (dispatch + compute)
"""

from __future__ import annotations

import argparse
import inspect
import multiprocessing as mp
import os
import sys
import time
from typing import Any

from benchmarks.common import (
    apply_torcpy_stealing,
    chunk_sequence,
    detect_mpi_size,
    detect_nodes,
    generate_uneven_workload,
    make_result_row,
    parse_bool_flag,
    uneven_work_chunk,
    write_result_rows,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark 1: nierówny map (CPU-bound).")
    parser.add_argument(
        "--library",
        required=True,
        choices=["sequential", "torcpy", "multiprocessing", "mpi4py_futures"],
        help="Biblioteka równoległa lub baseline sekwencyjny.",
    )
    parser.add_argument("--tasks", type=int, default=256, help="Liczba zadań (domyślnie 256).")
    parser.add_argument(
        "--base-work",
        type=int,
        default=75000,
        help="Bazowa liczba iteracji lekkiego zadania (domyślnie 75000).",
    )
    parser.add_argument(
        "--profile",
        choices=["skewed", "bimodal", "graded"],
        default="skewed",
        help="Rozkład kosztów zadań (domyślnie skewed).",
    )
    parser.add_argument("--chunksize", type=int, default=1, help="Liczba zadań w jednej porcji.")
    parser.add_argument("--repeats", type=int, default=3, help="Liczba powtórzeń pomiaru.")
    parser.add_argument("--workers", type=int, default=1, help="Liczba procesów dla multiprocessing.")
    parser.add_argument("--nodes", type=int, default=None, help="Liczba węzłów (domyślnie ze Slurma).")
    parser.add_argument(
        "--stealing",
        type=str,
        default=os.environ.get("TORCPY_STEALING", "False"),
        help="Work stealing torcpy: 0/1 lub False/True.",
    )
    parser.add_argument(
        "--api",
        choices=["submit", "map"],
        default="submit",
        help="'submit' (domyślnie: osobny pomiar dispatch i compute) lub 'map' (bezpośrednie map()).",
    )
    parser.add_argument("--stage", type=str, default=os.environ.get("BENCH_STAGE", "manual"))
    parser.add_argument("--notes", type=str, default="")
    parser.add_argument("--output-dir", type=str, default=None)
    return parser.parse_args()


def _problem_size_str(args: argparse.Namespace) -> str:
    return f"tasks={args.tasks};base={args.base_work};profile={args.profile}"


def _run_sequential(args: argparse.Namespace, workload: list[tuple[int, int]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    chunks = chunk_sequence(workload, args.chunksize)
    ref_checksum: int | None = None

    for rep in range(1, args.repeats + 1):
        t0 = time.perf_counter()
        checksum = 0
        for ch in chunks:
            checksum ^= uneven_work_chunk(ch)
        total_s = time.perf_counter() - t0

        if ref_checksum is None:
            ref_checksum = checksum
        elif checksum != ref_checksum:
            raise RuntimeError("Niespójna suma kontrolna w biegu sekwencyjnym!")

        rows.append(
            make_result_row(
                benchmark="uneven_map",
                library="sequential",
                nodes=1,
                mpi_procs=1,
                torcpy_workers=1,
                torcpy_stealing=0,
                chunksize=args.chunksize,
                server_yieldtime=0.0,
                worker_yieldtime=0.0,
                dispatch_time_s=0.0,
                compute_time_s=total_s,
                total_time_s=total_s,
                problem_size=_problem_size_str(args),
                repeat=rep,
                effective_workers=1,
                stage=args.stage,
                notes=args.notes or "baseline_T1",
            )
        )
        print(
            f"[uneven_map][sequential][rep {rep}/{args.repeats}] "
            f"total={total_s:.4f}s checksum={checksum}"
        )
    return rows


def _run_multiprocessing(
    args: argparse.Namespace, workload: list[tuple[int, int]]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    workers = max(1, int(args.workers))
    ref_checksum: int | None = None

    with mp.Pool(processes=workers) as pool:
        for rep in range(1, args.repeats + 1):
            t0 = time.perf_counter()
            chunks = chunk_sequence(workload, args.chunksize)
            if args.api == "map":
                t1 = time.perf_counter()
                results = pool.map(uneven_work_chunk, chunks, chunksize=1)
                t2 = time.perf_counter()
            else:
                handles = [pool.apply_async(uneven_work_chunk, (ch,)) for ch in chunks]
                t1 = time.perf_counter()
                results = [h.get() for h in handles]
                t2 = time.perf_counter()

            checksum = 0
            for val in results:
                checksum ^= val
            if ref_checksum is None:
                ref_checksum = checksum
            elif checksum != ref_checksum:
                raise RuntimeError("Niespójna suma kontrolna w multiprocessing!")

            dispatch_s = t1 - t0
            compute_s = t2 - t1
            total_s = t2 - t0

            rows.append(
                make_result_row(
                    benchmark="uneven_map",
                    library="multiprocessing",
                    nodes=1,
                    mpi_procs=workers,
                    torcpy_workers=1,
                    torcpy_stealing=0,
                    chunksize=args.chunksize,
                    server_yieldtime=0.0,
                    worker_yieldtime=0.0,
                    dispatch_time_s=dispatch_s,
                    compute_time_s=compute_s,
                    total_time_s=total_s,
                    problem_size=_problem_size_str(args),
                    repeat=rep,
                    effective_workers=workers,
                    stage=args.stage,
                    notes=args.notes or f"api={args.api}",
                )
            )
            print(
                f"[uneven_map][multiprocessing][w={workers}][c={args.chunksize}]"
                f"[rep {rep}/{args.repeats}] dispatch={dispatch_s:.4f}s "
                f"compute={compute_s:.4f}s total={total_s:.4f}s"
            )
    return rows


def _run_mpi4py_futures(
    args: argparse.Namespace, workload: list[tuple[int, int]]
) -> list[dict[str, Any]]:
    from mpi4py import MPI  # type: ignore
    from mpi4py.futures import MPIPoolExecutor  # type: ignore

    mpi_size = int(MPI.COMM_WORLD.Get_size())
    if mpi_size < 2:
        raise SystemExit(
            "[ERROR] mpi4py.futures wymaga co najmniej 2 procesów MPI (1 master + >=1 worker). "
            "Uruchom np.: mpirun -n 2 python3 -m mpi4py.futures benchmarks/bench_uneven_map.py --library mpi4py_futures"
        )

    nodes = detect_nodes(args.nodes)
    eff_workers = mpi_size - 1  # Rank 0 jest masterem i nie liczy zadań
    rows: list[dict[str, Any]] = []
    ref_checksum: int | None = None

    with MPIPoolExecutor() as executor:
        for rep in range(1, args.repeats + 1):
            t0 = time.perf_counter()
            chunks = chunk_sequence(workload, args.chunksize)
            if args.api == "map":
                t1 = time.perf_counter()
                results = list(executor.map(uneven_work_chunk, chunks, chunksize=1))
                t2 = time.perf_counter()
            else:
                futures = [executor.submit(uneven_work_chunk, ch) for ch in chunks]
                t1 = time.perf_counter()
                results = [f.result() for f in futures]
                t2 = time.perf_counter()

            checksum = 0
            for val in results:
                checksum ^= val
            if ref_checksum is None:
                ref_checksum = checksum
            elif checksum != ref_checksum:
                raise RuntimeError("Niespójna suma kontrolna w mpi4py.futures!")

            dispatch_s = t1 - t0
            compute_s = t2 - t1
            total_s = t2 - t0

            rows.append(
                make_result_row(
                    benchmark="uneven_map",
                    library="mpi4py_futures",
                    nodes=nodes,
                    mpi_procs=mpi_size,
                    torcpy_workers=1,
                    torcpy_stealing=0,
                    chunksize=args.chunksize,
                    server_yieldtime=0.0,
                    worker_yieldtime=0.0,
                    dispatch_time_s=dispatch_s,
                    compute_time_s=compute_s,
                    total_time_s=total_s,
                    problem_size=_problem_size_str(args),
                    repeat=rep,
                    effective_workers=eff_workers,
                    stage=args.stage,
                    notes=args.notes or f"master_plus_{eff_workers}_workers;api={args.api}",
                )
            )
            print(
                f"[uneven_map][mpi4py_futures][N={nodes}][P={mpi_size} (W={eff_workers})]"
                f"[c={args.chunksize}][rep {rep}/{args.repeats}] "
                f"dispatch={dispatch_s:.4f}s compute={compute_s:.4f}s total={total_s:.4f}s"
            )
    return rows


def _call_torc_map_safe(torc: Any, chunks: list[list[tuple[int, int]]]) -> list[int]:
    sig = inspect.signature(torc.map)
    if "chunksize" in sig.parameters:
        return list(torc.map(uneven_work_chunk, chunks, chunksize=1))
    return list(torc.map(uneven_work_chunk, chunks))


def _run_torcpy_main(args: argparse.Namespace) -> None:
    import torcpy as torc  # type: ignore

    stealing = parse_bool_flag(args.stealing, default=False)
    apply_torcpy_stealing(torc, stealing)

    nodes = detect_nodes(args.nodes)
    mpi_size = detect_mpi_size()
    torcpy_workers = int(os.environ.get("TORCPY_WORKERS", "1"))
    server_yt = float(os.environ.get("TORCPY_SERVER_YIELDTIME", "0.01"))
    worker_yt = float(os.environ.get("TORCPY_WORKER_YIELDTIME", "0.01"))
    eff_workers = mpi_size * torcpy_workers

    workload = generate_uneven_workload(args.tasks, args.base_work, profile=args.profile)
    rows: list[dict[str, Any]] = []
    ref_checksum: int | None = None

    for rep in range(1, args.repeats + 1):
        t0 = time.perf_counter()
        chunks = chunk_sequence(workload, args.chunksize)
        if args.api == "map":
            t1 = time.perf_counter()
            results = _call_torc_map_safe(torc, chunks)
            t2 = time.perf_counter()
        else:
            tasks = [torc.submit(uneven_work_chunk, ch) for ch in chunks]
            t1 = time.perf_counter()
            torc.wait()
            results = [t.result() for t in tasks]
            t2 = time.perf_counter()

        checksum = 0
        for val in results:
            checksum ^= val
        if ref_checksum is None:
            ref_checksum = checksum
        elif checksum != ref_checksum:
            raise RuntimeError("Niespójna suma kontrolna w torcpy!")

        dispatch_s = t1 - t0
        compute_s = t2 - t1
        total_s = t2 - t0

        rows.append(
            make_result_row(
                benchmark="uneven_map",
                library="torcpy",
                nodes=nodes,
                mpi_procs=mpi_size,
                torcpy_workers=torcpy_workers,
                torcpy_stealing=int(stealing),
                chunksize=args.chunksize,
                server_yieldtime=server_yt,
                worker_yieldtime=worker_yt,
                dispatch_time_s=dispatch_s,
                compute_time_s=compute_s,
                total_time_s=total_s,
                problem_size=_problem_size_str(args),
                repeat=rep,
                effective_workers=eff_workers,
                stage=args.stage,
                notes=args.notes or f"api={args.api}",
            )
        )
        print(
            f"[uneven_map][torcpy][N={nodes}][P={mpi_size}][W={torcpy_workers}]"
            f"[steal={int(stealing)}][c={args.chunksize}][sy={server_yt:g}][wy={worker_yt:g}]"
            f"[rep {rep}/{args.repeats}] dispatch={dispatch_s:.4f}s "
            f"compute={compute_s:.4f}s total={total_s:.4f}s"
        )

    prefix = (
        f"uneven_torcpy_N{nodes}_P{mpi_size}_W{torcpy_workers}"
        f"_S{int(stealing)}_C{args.chunksize}"
    )
    out_path = write_result_rows(rows, output_dir=args.output_dir, file_prefix=prefix)
    print(f"Zapisano wyniki CSV: {out_path}")


_CLI_ARGS: argparse.Namespace | None = None


def _torcpy_entry() -> None:
    assert _CLI_ARGS is not None
    _run_torcpy_main(_CLI_ARGS)


def main() -> None:
    global _CLI_ARGS
    args = parse_args()
    _CLI_ARGS = args

    if args.library == "torcpy":
        import torcpy as torc  # type: ignore

        torc.start(_torcpy_entry)
        return

    workload = generate_uneven_workload(args.tasks, args.base_work, profile=args.profile)

    if args.library == "sequential":
        rows = _run_sequential(args, workload)
        prefix = f"uneven_seq_C{args.chunksize}"
    elif args.library == "multiprocessing":
        rows = _run_multiprocessing(args, workload)
        prefix = f"uneven_mp_W{args.workers}_C{args.chunksize}"
    elif args.library == "mpi4py_futures":
        rows = _run_mpi4py_futures(args, workload)
        prefix = f"uneven_mpi4py_P{detect_mpi_size()}_C{args.chunksize}"
    else:
        raise ValueError(f"Nieznana biblioteka: {args.library}")

    out_path = write_result_rows(rows, output_dir=args.output_dir, file_prefix=prefix)
    print(f"Zapisano wyniki CSV: {out_path}")


if __name__ == "__main__":
    main()
