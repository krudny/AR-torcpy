#!/usr/bin/env python3
"""Test bazowy rozkładu zadań torcpy między procesami MPI i węzłami klastra.

Uruchomienie (na Aresie przez sbatch / mpirun):
    mpirun -n 8 python3 benchmarks/test_map.py --tasks 200
"""

from __future__ import annotations

import argparse
import collections
import os
import socket
import time

import torcpy as torc  # type: ignore
from mpi4py import MPI  # type: ignore

from benchmarks.common import apply_torcpy_stealing, parse_bool_flag


def work(i: int) -> tuple[str, int, int, int]:
    """Krótkie zadanie CPU-bound zwracające (hostname, mpi_rank, pid, checksum)."""
    acc = (i * 2654435761) & 0xFFFFFFFF
    for step in range(8000):
        acc = ((acc * 1664525 + 1013904223) ^ step) & 0xFFFFFFFF
    rank = MPI.COMM_WORLD.Get_rank()
    return socket.gethostname(), rank, os.getpid(), acc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Bazowy test torc.map na klastrze.")
    parser.add_argument("--tasks", type=int, default=200, help="Liczba zadań (domyślnie 200).")
    parser.add_argument(
        "--stealing",
        type=str,
        default=os.environ.get("TORCPY_STEALING", "False"),
        help="Work stealing: 0/1 lub False/True.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    stealing = parse_bool_flag(args.stealing, default=False)
    apply_torcpy_stealing(torc, stealing)

    t0 = time.perf_counter()
    results = torc.map(work, range(args.tasks))
    elapsed = time.perf_counter() - t0

    hosts = [row[0] for row in results]
    unique_hosts = sorted(set(hosts))
    by_host = collections.Counter(hosts)
    by_proc = collections.Counter((row[0], row[1], row[2]) for row in results)

    print(
        f"tasks: {len(results)} "
        f"hosts: {unique_hosts} "
        f"mpi_procs: {MPI.COMM_WORLD.Get_size()} "
        f"stealing: {int(stealing)} "
        f"time: {elapsed:.4f} s"
    )
    print("Rozkład po węzłach:")
    for host, count in sorted(by_host.items()):
        print(f"  host={host}: {count} zadań")

    print("Rozkład po procesach (host, rank, pid):")
    for (host, rank, pid), count in sorted(by_proc.items(), key=lambda kv: kv[0][1]):
        print(f"  rank={rank:2d} host={host} pid={pid}: {count:3d} zadań")


if __name__ == "__main__":
    torc.start(main)
