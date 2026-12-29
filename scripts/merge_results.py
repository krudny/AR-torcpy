#!/usr/bin/env python3
"""Bezpiecznie scala surowe pliki CSV (results/raw/*.csv) do results/benchmarks.csv.

Użycie:
    python3 scripts/merge_results.py
    python3 scripts/merge_results.py --exclude-smoke
"""

from __future__ import annotations

import argparse
import collections
import csv
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from benchmarks.common import CSV_FIELDNAMES


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scalanie plików CSV z results/raw/.")
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=REPO_ROOT / "results" / "raw",
        help="Katalog z surowymi plikami CSV per JobID.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "results" / "benchmarks.csv",
        help="Ścieżka docelowego scalonego pliku CSV.",
    )
    parser.add_argument(
        "--exclude-smoke",
        action="store_true",
        help="Pomiń wiersze z etapu smoke testu.",
    )
    return parser.parse_args()


def _sort_key(row: dict[str, str]) -> tuple:
    def to_int(val: str) -> int:
        try:
            return int(val)
        except Exception:
            return 0

    def to_float(val: str) -> float:
        try:
            return float(val)
        except Exception:
            return 0.0

    return (
        row.get("stage", ""),
        row.get("benchmark", ""),
        row.get("library", ""),
        to_int(row.get("nodes", "0")),
        to_int(row.get("mpi_procs", "0")),
        to_int(row.get("torcpy_workers", "0")),
        to_int(row.get("torcpy_stealing", "0")),
        to_int(row.get("chunksize", "0")),
        to_float(row.get("server_yieldtime", "0")),
        to_float(row.get("worker_yieldtime", "0")),
        to_int(row.get("repeat", "0")),
        row.get("timestamp", ""),
    )


def main() -> None:
    args = parse_args()
    raw_files = sorted(args.raw_dir.glob("*.csv"))
    if not raw_files:
        print(f"[WARN] Brak plików CSV w {args.raw_dir}")
        return

    seen_keys: set[tuple] = set()
    merged_rows: list[dict[str, str]] = []

    for csv_path in raw_files:
        with csv_path.open("r", newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                if args.exclude_smoke and row.get("stage") == "smoke":
                    continue
                normalized = {col: row.get(col, "") for col in CSV_FIELDNAMES}
                dedup_key = tuple(normalized[col] for col in CSV_FIELDNAMES)
                if dedup_key in seen_keys:
                    continue
                seen_keys.add(dedup_key)
                merged_rows.append(normalized)

    merged_rows.sort(key=_sort_key)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp_out = args.output.with_suffix(".csv.tmp")
    with tmp_out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        writer.writerows(merged_rows)
    os.replace(tmp_out, args.output)

    counts = collections.Counter(
        (r.get("stage", ""), r.get("benchmark", ""), r.get("library", "")) for r in merged_rows
    )
    print(f"Scalono {len(raw_files)} plików -> {args.output} ({len(merged_rows)} wierszy):")
    for (stage, bench, lib), cnt in sorted(counts.items()):
        print(f"  stage={stage:8s} benchmark={bench:12s} library={lib:16s}: {cnt:4d} wierszy")


if __name__ == "__main__":
    main()
