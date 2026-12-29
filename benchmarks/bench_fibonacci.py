#!/usr/bin/env python3
"""Benchmark 2: rekurencyjny Fibonacci z konfigurowalnym progiem odcięcia (cutoff).

Porównywane tryby (`--library`):
- sequential      : czysty rekurencyjny fib_seq(n) na 1 rdzeniu (baseline T_1 do speedupu)
- torcpy          : prawdziwe zagnieżdżone zadania (`torc.submit` + `torc.wait()`, Listing 1
                    z artykułu SoftwareX 2020)
- multiprocessing : 1-poziomowy baseline (rozwinięcie drzewa do cutoffu na koordinatorze,
                    ponieważ multiprocessing nie wspiera zagnieżdżonych zadań w puli)
- mpi4py_futures  : 1-poziomowy baseline na klastrze (rozwinięcie drzewa do cutoffu na masterze,
                    ponieważ mpi4py.futures nie wspiera zagnieżdżonych zadań, a master nie liczy)
"""

from __future__ import annotations

import argparse
import multiprocessing as mp
import os
import time
from typing import Any

from benchmarks.common import (
    apply_torcpy_stealing,
    chunk_sequence,
    detect_mpi_size,
    detect_nodes,
    expand_fib_leaves,
    fib_chunk_seq,
    fib_iter,
    fib_seq,
    fib_torc_nested,
    make_result_row,
    parse_bool_flag,
    write_result_rows,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark 2: rekurencyjny Fibonacci.")
    parser.add_argument(
        "--library",
        required=True,
        choices=["sequential", "torcpy", "multiprocessing", "mpi4py_futures"],
        help="Biblioteka równoległa lub baseline sekwencyjny.",
    )
    parser.add_argument("--n", type=int, default=40, help="Parametr n dla fib(n) (domyślnie 40).")
    parser.add_argument(
        "--cutoff",
        type=int,
        default=30,
        help="Próg odcięcia rekurencji równoległej (dla n <= cutoff liczy sekwencyjnie).",
    )
    parser.add_argument(
        "--chunksize",
        type=int,
        default=1,
        help="Porcja liści dla baseline 1-poziomowego (mp / mpi4py_futures).",
    )
    parser.add_argument("--repeats", type=int, default=3, help="Liczba powtórzeń pomiaru.")
    parser.add_argument("--workers", type=int, default=1, help="Liczba procesów dla multiprocessing.")
    parser.add_argument("--nodes", type=int, default=None, help="Liczba węzłów (domyślnie ze Slurma).")
    parser.add_argument(
        "--stealing",
        type=str,
        default=os.environ.get("TORCPY_STEALING", "False"),
        help="Work stealing torcpy: 0/1 lub False/True.",
    )
    parser.add_argument("--stage", type=str, default=os.environ.get("BENCH_STAGE", "manual"))
    parser.add_argument("--notes", type=str, default="")
    parser.add_argument("--output-dir", type=str, default=None)
    return parser.parse_args()


def _problem_size_str(args: argparse.Namespace) -> str:
    return f"n={args.n};cutoff={args.cutoff}"


def _verify_fib(n: int, result: int, expected: int) -> None:
    if result != expected:
        raise RuntimeError(f"Błędny wynik fib({n}): otrzymano {result}, oczekiwano {expected}")


def _run_sequential(args: argparse.Namespace, expected: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for rep in range(1, args.repeats + 1):
        t0 = time.perf_counter()
        val = fib_seq(args.n)
        total_s = time.perf_counter() - t0
        _verify_fib(args.n, val, expected)

        rows.append(
            make_result_row(
                benchmark="fibonacci",
                library="sequential",
                nodes=1,
                mpi_procs=1,
                torcpy_workers=1,
                torcpy_stealing=0,
                chunksize=1,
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
            f"[fibonacci][sequential][n={args.n}][rep {rep}/{args.repeats}] "
            f"val={val} total={total_s:.4f}s"
        )
    return rows


def _run_multiprocessing(args: argparse.Namespace, expected: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    workers = max(1, int(args.workers))

    with mp.Pool(processes=workers) as pool:
        for rep in range(1, args.repeats + 1):
            t0 = time.perf_counter()
            leaves = expand_fib_leaves(args.n, args.cutoff)
            chunks = chunk_sequence(leaves, args.chunksize)
            handles = [pool.apply_async(fib_chunk_seq, (ch,)) for ch in chunks]
            t1 = time.perf_counter()
            val = sum(h.get() for h in handles)
            t2 = time.perf_counter()

            _verify_fib(args.n, val, expected)
            dispatch_s = t1 - t0
            compute_s = t2 - t1
            total_s = t2 - t0

            rows.append(
                make_result_row(
                    benchmark="fibonacci",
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
                    notes=args.notes or f"flat_leaves={len(leaves)}",
                )
            )
            print(
                f"[fibonacci][multiprocessing][w={workers}][n={args.n}][cut={args.cutoff}]"
                f"[rep {rep}/{args.repeats}] leaves={len(leaves)} "
                f"dispatch={dispatch_s:.4f}s compute={compute_s:.4f}s total={total_s:.4f}s"
            )
    return rows


def _run_mpi4py_futures(args: argparse.Namespace, expected: int) -> list[dict[str, Any]]:
    from mpi4py import MPI  # type: ignore
    from mpi4py.futures import MPIPoolExecutor  # type: ignore

    mpi_size = int(MPI.COMM_WORLD.Get_size())
    if mpi_size < 2:
        raise SystemExit(
            "[ERROR] mpi4py.futures wymaga co najmniej 2 procesów MPI (1 master + >=1 worker). "
            "Uruchom np.: mpirun -n 2 python3 -m mpi4py.futures benchmarks/bench_fibonacci.py --library mpi4py_futures"
        )

    nodes = detect_nodes(args.nodes)
    eff_workers = mpi_size - 1
    rows: list[dict[str, Any]] = []

    with MPIPoolExecutor() as executor:
        for rep in range(1, args.repeats + 1):
            t0 = time.perf_counter()
            leaves = expand_fib_leaves(args.n, args.cutoff)
            chunks = chunk_sequence(leaves, args.chunksize)
            futures = [executor.submit(fib_chunk_seq, ch) for ch in chunks]
            t1 = time.perf_counter()
            val = sum(f.result() for f in futures)
            t2 = time.perf_counter()

            _verify_fib(args.n, val, expected)
            dispatch_s = t1 - t0
            compute_s = t2 - t1
            total_s = t2 - t0

            rows.append(
                make_result_row(
                    benchmark="fibonacci",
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
                    notes=args.notes or f"flat_leaves={len(leaves)};master_plus_{eff_workers}_workers",
                )
            )
            print(
                f"[fibonacci][mpi4py_futures][N={nodes}][P={mpi_size} (W={eff_workers})]"
                f"[n={args.n}][cut={args.cutoff}][rep {rep}/{args.repeats}] "
                f"leaves={len(leaves)} dispatch={dispatch_s:.4f}s "
                f"compute={compute_s:.4f}s total={total_s:.4f}s"
            )
    return rows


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
    expected = fib_iter(args.n)

    rows: list[dict[str, Any]] = []
    for rep in range(1, args.repeats + 1):
        t0 = time.perf_counter()
        val, crit_dispatch_s, leaf_cpu_s = fib_torc_nested(args.n, args.cutoff)
        total_s = time.perf_counter() - t0
        _verify_fib(args.n, val, expected)

        dispatch_s = min(crit_dispatch_s, total_s)
        compute_s = max(0.0, total_s - dispatch_s)
        base_note = f"nested_tasks;leaf_cpu_s={leaf_cpu_s:.3f}"
        row_notes = f"{args.notes};{base_note}" if args.notes else base_note

        rows.append(
            make_result_row(
                benchmark="fibonacci",
                library="torcpy",
                nodes=nodes,
                mpi_procs=mpi_size,
                torcpy_workers=torcpy_workers,
                torcpy_stealing=int(stealing),
                chunksize=1,
                server_yieldtime=server_yt,
                worker_yieldtime=worker_yt,
                dispatch_time_s=dispatch_s,
                compute_time_s=compute_s,
                total_time_s=total_s,
                problem_size=_problem_size_str(args),
                repeat=rep,
                effective_workers=eff_workers,
                stage=args.stage,
                notes=row_notes,
            )
        )
        print(
            f"[fibonacci][torcpy][N={nodes}][P={mpi_size}][W={torcpy_workers}]"
            f"[steal={int(stealing)}][n={args.n}][cut={args.cutoff}]"
            f"[sy={server_yt:g}][wy={worker_yt:g}][rep {rep}/{args.repeats}] "
            f"dispatch={dispatch_s:.4f}s wait+compute={compute_s:.4f}s "
            f"leaf_cpu={leaf_cpu_s:.3f}s total={total_s:.4f}s"
        )

    prefix = f"fib_torcpy_N{nodes}_P{mpi_size}_W{torcpy_workers}_S{int(stealing)}_n{args.n}_c{args.cutoff}"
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
    expected = fib_iter(args.n)

    if args.library == "torcpy":
        import torcpy as torc  # type: ignore

        torc.start(_torcpy_entry)
        return

    if args.library == "sequential":
        rows = _run_sequential(args, expected)
        prefix = f"fib_seq_n{args.n}_c{args.cutoff}"
    elif args.library == "multiprocessing":
        rows = _run_multiprocessing(args, expected)
        prefix = f"fib_mp_W{args.workers}_n{args.n}_c{args.cutoff}"
    elif args.library == "mpi4py_futures":
        rows = _run_mpi4py_futures(args, expected)
        prefix = f"fib_mpi4py_P{detect_mpi_size()}_n{args.n}_c{args.cutoff}"
    else:
        raise ValueError(f"Nieznana biblioteka: {args.library}")

    out_path = write_result_rows(rows, output_dir=args.output_dir, file_prefix=prefix)
    print(f"Zapisano wyniki CSV: {out_path}")


if __name__ == "__main__":
    main()
