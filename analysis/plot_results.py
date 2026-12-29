#!/usr/bin/env python3
"""Generowanie wykresów i tabel podsumowujących z wyników benchmarków torcpy.

Użycie:
    python3 analysis/plot_results.py
    python3 analysis/plot_results.py --input results/benchmarks.csv --agg median
    python3 analysis/plot_results.py --agg mean --include-smoke
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent

# Spójna paleta kolorów nawiązująca do prezentacji projektu
COLORS = {
    "accent": "#e8512a",
    "accent_dark": "#b53616",
    "ink": "#1b1b1a",
    "mute": "#77766f",
    "blue": "#2563eb",
    "blue_light": "#60a5fa",
    "green": "#15803d",
    "purple": "#7c3aed",
    "amber": "#d97706",
    "grid": "#e5e4df",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analiza i wykresy wyników benchmarków torcpy.")
    parser.add_argument(
        "--input",
        type=Path,
        default=REPO_ROOT / "results" / "benchmarks.csv",
        help="Ścieżka do scalonego pliku benchmarks.csv.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=REPO_ROOT / "results" / "plots",
        help="Katalog docelowy dla wykresów PNG i tabeli podsumowującej.",
    )
    parser.add_argument(
        "--agg",
        choices=["median", "mean"],
        default="median",
        help="Agregacja powtórzeń na wykresach (domyślnie median).",
    )
    parser.add_argument(
        "--include-smoke",
        action="store_true",
        help="Uwzględnij wiersze z etapu smoke (domyślnie pomijane).",
    )
    return parser.parse_args()


def _configure_style() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "#fbfbf9",
            "axes.facecolor": "#ffffff",
            "axes.edgecolor": "#cfcdc5",
            "axes.labelcolor": COLORS["ink"],
            "text.color": COLORS["ink"],
            "xtick.color": COLORS["ink"],
            "ytick.color": COLORS["ink"],
            "grid.color": COLORS["grid"],
            "grid.linestyle": "--",
            "grid.alpha": 0.8,
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "legend.frameon": True,
            "legend.facecolor": "#ffffff",
            "legend.edgecolor": "#d8d6cf",
        }
    )


def load_data(input_path: Path, include_smoke: bool) -> pd.DataFrame:
    if not input_path.exists():
        raw_dir = REPO_ROOT / "results" / "raw"
        raw_files = sorted(raw_dir.glob("*.csv"))
        if not raw_files:
            raise SystemExit(
                f"[ERROR] Brak pliku {input_path} oraz brak surowych CSV w {raw_dir}."
            )
        df = pd.concat((pd.read_csv(f) for f in raw_files), ignore_index=True)
    else:
        df = pd.read_csv(input_path)

    if df.empty:
        raise SystemExit("[ERROR] Plik wynikowy jest pusty — brak danych do wykreślenia.")

    if not include_smoke and "stage" in df.columns:
        non_smoke = df[df["stage"] != "smoke"]
        if not non_smoke.empty:
            df = non_smoke
        else:
            print("[WARN] W danych są wyłącznie wyniki 'smoke' — rysuję je jako podgląd.")

    numeric_cols = [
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
        "repeat",
        "effective_workers",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Uzupełnij effective_workers gdyby plik pochodził ze starszej wersji
    if "effective_workers" not in df.columns or df["effective_workers"].isna().any():
        eff = df["mpi_procs"] * df["torcpy_workers"].fillna(1)
        is_mpi_fut = df["library"] == "mpi4py_futures"
        eff = np.where(is_mpi_fut, np.maximum(1, df["mpi_procs"] - 1), eff)
        is_seq = df["library"] == "sequential"
        eff = np.where(is_seq, 1, eff)
        df["effective_workers"] = eff.astype(int)

    return df


def compute_baselines(df: pd.DataFrame, agg: str) -> dict[tuple[str, str], tuple[float, str]]:
    """Wyznacza bazowy czas T_1 dla każdej pary (benchmark, problem_size).

    Preferuje czysty pomiar `sequential`. Jeśli brak, używa 1-workerowego
    pomiaru `multiprocessing` lub `torcpy`.
    """
    baselines: dict[tuple[str, str], tuple[float, str]] = {}
    agg_fn = "median" if agg == "median" else "mean"

    for (bench, psize), grp in df.groupby(["benchmark", "problem_size"]):
        seq = grp[grp["library"] == "sequential"]
        if not seq.empty:
            t1 = float(getattr(seq["total_time_s"], agg_fn)())
            baselines[(bench, psize)] = (t1, "sequential T_1")
            continue

        single = grp[grp["effective_workers"] == 1]
        if not single.empty:
            t1 = float(getattr(single["total_time_s"], agg_fn)())
            src = str(single["library"].iloc[0])
            baselines[(bench, psize)] = (t1, f"{src} (1 worker)")
            continue

        t_max = float(grp["total_time_s"].max())
        baselines[(bench, psize)] = (t_max, "fallback max")
    return baselines


def aggregate_summary(
    df: pd.DataFrame,
    baselines: dict[tuple[str, str], tuple[float, str]],
    agg: str,
) -> pd.DataFrame:
    group_cols = [
        "stage",
        "benchmark",
        "problem_size",
        "library",
        "nodes",
        "mpi_procs",
        "torcpy_workers",
        "effective_workers",
        "torcpy_stealing",
        "chunksize",
        "server_yieldtime",
        "worker_yieldtime",
    ]
    present_cols = [c for c in group_cols if c in df.columns]
    grouped = (
        df.groupby(present_cols, dropna=False)
        .agg(
            n_repeats=("total_time_s", "count"),
            total_median_s=("total_time_s", "median"),
            total_mean_s=("total_time_s", "mean"),
            total_std_s=("total_time_s", "std"),
            dispatch_median_s=("dispatch_time_s", "median"),
            compute_median_s=("compute_time_s", "median"),
        )
        .reset_index()
    )
    grouped["total_std_s"] = grouped["total_std_s"].fillna(0.0)
    time_col = "total_median_s" if agg == "median" else "total_mean_s"

    t1_vals = []
    t1_srcs = []
    for _, row in grouped.iterrows():
        t1, src = baselines.get((row["benchmark"], row["problem_size"]), (np.nan, ""))
        t1_vals.append(t1)
        t1_srcs.append(src)

    grouped["t1_baseline_s"] = t1_vals
    grouped["t1_source"] = t1_srcs
    grouped["speedup"] = grouped["t1_baseline_s"] / grouped[time_col]
    grouped["efficiency_pct"] = 100.0 * grouped["speedup"] / grouped["effective_workers"]
    return grouped


def _select_main_problem_size(df_bench: pd.DataFrame) -> str:
    """Wybiera dominujący problem_size dla danego benchmarku (najwięcej pomiarów)."""
    return str(df_bench["problem_size"].value_counts().index[0])


def plot_speedup(summary: pd.DataFrame, benchmark: str, out_dir: Path, agg: str) -> None:
    sub = summary[
        (summary["benchmark"] == benchmark)
        & (summary["stage"].isin(["stage1", "manual", "smoke"]))
    ].copy()
    if sub.empty:
        print(f"[SKIP] Brak danych Etapu 1 do wykresu speedup dla '{benchmark}'.")
        return

    psize = _select_main_problem_size(sub)
    sub = sub[sub["problem_size"] == psize]
    # Standardowy przekrój: chunksize=1, torcpy_workers=1, domyślne yieldtime
    base = sub[
        (sub["chunksize"] == 1)
        & (sub["torcpy_workers"] == 1)
        & (sub["library"] != "sequential")
    ]
    if base.empty:
        print(f"[SKIP] Brak serii skalowania (chunksize=1, W=1) dla '{benchmark}'.")
        return

    fig, ax = plt.subplots(figsize=(9.5, 5.8), dpi=160)

    series_specs = [
        ("torcpy", 1, 1, "torcpy (1 węzeł, stealing=1)", COLORS["accent"], "o", "-"),
        ("torcpy", 2, 1, "torcpy (2 węzły, stealing=1)", COLORS["accent_dark"], "s", "-"),
        ("torcpy", 1, 0, "torcpy (1 węzeł, stealing=0)", COLORS["amber"], "o", "--"),
        ("torcpy", 2, 0, "torcpy (2 węzły, stealing=0)", COLORS["mute"], "s", "--"),
        ("multiprocessing", 1, 0, "multiprocessing (1 węzeł)", COLORS["green"], "^", "-"),
        (
            "mpi4py_futures",
            1,
            0,
            "mpi4py.futures (1 węzeł; 1 master + W workerów)",
            COLORS["blue"],
            "D",
            "-.",
        ),
        (
            "mpi4py_futures",
            2,
            0,
            "mpi4py.futures (2 węzły; 1 master + W workerów)",
            COLORS["purple"],
            "v",
            "-.",
        ),
    ]

    max_w = 1
    plotted = 0
    for lib, nodes, steal, label, color, marker, ls in series_specs:
        s = base[
            (base["library"] == lib)
            & (base["nodes"] == nodes)
            & (base["torcpy_stealing"] == steal)
        ].sort_values("effective_workers")
        if s.empty:
            continue
        x = s["effective_workers"].to_numpy()
        y = s["speedup"].to_numpy()
        max_w = max(max_w, int(x.max()))
        ax.plot(x, y, label=label, color=color, marker=marker, linestyle=ls, linewidth=2.2, markersize=7)
        plotted += 1

    if plotted == 0:
        plt.close(fig)
        return

    ideal_x = np.array([1, max_w], dtype=float)
    ax.plot(ideal_x, ideal_x, label="Skalowanie idealne (S = W)", color="#9a988f", linestyle=":", linewidth=1.8)

    t1_s = float(base["t1_baseline_s"].iloc[0])
    t1_src = str(base["t1_source"].iloc[0])
    pretty_name = "Nierówny map (CPU-bound)" if benchmark == "uneven_map" else "Rekurencyjny Fibonacci"
    ax.set_title(f"Speedup — {pretty_name}\n({psize} | punkt odniesienia: {t1_src} = {t1_s:.2f} s, {agg})")
    ax.set_xlabel("Liczba workerów obliczeniowych W (dla mpi4py.futures: P_MPI - 1, bo rank 0 to master)")
    ax.set_ylabel("Speedup ($T_1 / T_W$)")
    ax.set_xlim(left=0.5, right=max_w + 0.8)
    ax.set_ylim(bottom=0)
    ax.grid(True)
    ax.legend(loc="upper left", fontsize=9.2)

    out_path = out_dir / f"speedup_{benchmark}.png"
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
    print(f"[PLOT] Zapisano: {out_path}")


def plot_stealing_impact(summary: pd.DataFrame, out_dir: Path, agg: str) -> None:
    sub = summary[
        (summary["library"] == "torcpy")
        & (summary["torcpy_workers"] == 1)
        & (summary["chunksize"] == 1)
        & (summary["stage"].isin(["stage1", "manual", "smoke"]))
    ].copy()
    if sub.empty or sub["torcpy_stealing"].nunique() < 2:
        print("[SKIP] Brak par stealing=0 i stealing=1 do wykresu wpływu work stealingu.")
        return

    benchmarks = [b for b in ("uneven_map", "fibonacci") if b in sub["benchmark"].unique()]
    if not benchmarks:
        return

    fig, axes = plt.subplots(1, len(benchmarks), figsize=(6.2 * len(benchmarks), 5.0), dpi=160)
    if len(benchmarks) == 1:
        axes = [axes]

    time_col = "total_median_s" if agg == "median" else "total_mean_s"

    for ax, bench in zip(axes, benchmarks):
        bsub = sub[sub["benchmark"] == bench]
        psize = _select_main_problem_size(bsub)
        bsub = bsub[bsub["problem_size"] == psize]

        piv = bsub.pivot_table(
            index=["nodes", "mpi_procs"],
            columns="torcpy_stealing",
            values=time_col,
            aggfunc="first",
        ).dropna()

        if piv.empty or 0 not in piv.columns or 1 not in piv.columns:
            ax.set_visible(False)
            continue

        labels = [f"{int(n)}N/{int(p)}P" for n, p in piv.index]
        x = np.arange(len(labels))
        width = 0.36

        b0 = ax.bar(x - width / 2, piv[0], width, label="TORCPY_STEALING=0 (wył.)", color=COLORS["mute"])
        b1 = ax.bar(x + width / 2, piv[1], width, label="TORCPY_STEALING=1 (wł.)", color=COLORS["accent"])

        for idx, (t0, t1) in enumerate(zip(piv[0], piv[1])):
            gain_pct = 100.0 * (t0 - t1) / t0 if t0 > 0 else 0.0
            top = max(t0, t1)
            sign = "+" if gain_pct >= 0 else ""
            ax.text(
                x[idx],
                top * 1.03,
                f"{sign}{gain_pct:.0f}%",
                ha="center",
                va="bottom",
                fontsize=8.5,
                fontweight="bold",
                color=COLORS["accent_dark"] if gain_pct > 0 else COLORS["mute"],
            )

        pretty = "Nierówny map" if bench == "uneven_map" else "Fibonacci"
        ax.set_title(f"Wpływ work stealingu — {pretty}")
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=25, ha="right")
        ax.set_ylabel(f"Czas całkowity ({agg}) [s]")
        ax.set_xlabel("Konfiguracja (węzły / procesy MPI)")
        ax.grid(True, axis="y")
        ax.legend()

    out_path = out_dir / "impact_stealing.png"
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
    print(f"[PLOT] Zapisano: {out_path}")


def plot_workers_gil_impact(summary: pd.DataFrame, out_dir: Path, agg: str) -> None:
    sub = summary[
        (summary["library"] == "torcpy")
        & (summary["nodes"] == 1)
        & (summary["torcpy_stealing"] == 1)
        & (summary["chunksize"] == 1)
        & (summary["stage"].isin(["stage1", "manual", "smoke"]))
    ].copy()
    if sub.empty or sub["torcpy_workers"].nunique() < 2:
        print("[SKIP] Brak danych dla różnych TORCPY_WORKERS (1/2/4) do wykresu efektu GIL.")
        return

    benchmarks = [b for b in ("uneven_map", "fibonacci") if b in sub["benchmark"].unique()]
    fig, axes = plt.subplots(1, len(benchmarks), figsize=(6.2 * len(benchmarks), 5.0), dpi=160)
    if len(benchmarks) == 1:
        axes = [axes]

    worker_colors = {1: COLORS["accent"], 2: COLORS["blue"], 4: COLORS["purple"]}

    for ax, bench in zip(axes, benchmarks):
        bsub = sub[sub["benchmark"] == bench]
        psize = _select_main_problem_size(bsub)
        bsub = bsub[bsub["problem_size"] == psize]

        for w_val in sorted(bsub["torcpy_workers"].unique()):
            ws = bsub[bsub["torcpy_workers"] == w_val].sort_values("effective_workers")
            if ws.empty:
                continue
            ax.plot(
                ws["effective_workers"],
                ws["speedup"],
                marker="o",
                linewidth=2.2,
                color=worker_colors.get(int(w_val), COLORS["ink"]),
                label=f"TORCPY_WORKERS={int(w_val)} wątków/proces",
            )
            for _, row in ws.iterrows():
                ax.annotate(
                    f"{int(row['mpi_procs'])}P×{int(w_val)}W",
                    (row["effective_workers"], row["speedup"]),
                    textcoords="offset points",
                    xytext=(0, 6),
                    ha="center",
                    fontsize=7.8,
                    color=COLORS["mute"],
                )

        pretty = "Nierówny map" if bench == "uneven_map" else "Fibonacci"
        ax.set_title(f"Wpływ TORCPY_WORKERS (efekt GIL) — {pretty}")
        ax.set_xlabel("Łączna liczba workerów (procesy MPI × wątki/proces)")
        ax.set_ylabel("Speedup ($T_1 / T$)")
        ax.grid(True)
        ax.legend()

    out_path = out_dir / "impact_workers_gil.png"
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
    print(f"[PLOT] Zapisano: {out_path}")


def plot_chunksize_impact(summary: pd.DataFrame, out_dir: Path, agg: str) -> None:
    sub = summary[
        (summary["benchmark"] == "uneven_map")
        & (summary["stage"].isin(["stage1", "manual", "smoke"]))
        & (summary["torcpy_workers"] == 1)
    ].copy()
    if sub.empty or sub["chunksize"].nunique() < 2:
        print("[SKIP] Brak danych dla różnych wartości chunksize (np. 1/4/16).")
        return

    psize = _select_main_problem_size(sub)
    sub = sub[sub["problem_size"] == psize]
    time_col = "total_median_s" if agg == "median" else "total_mean_s"

    fig, ax = plt.subplots(figsize=(8.8, 5.2), dpi=160)
    specs = [
        ("torcpy", 1, 8, 1, "torcpy 1N/8P (stealing=1)", COLORS["accent"], "o", "-"),
        ("torcpy", 1, 8, 0, "torcpy 1N/8P (stealing=0)", COLORS["amber"], "o", "--"),
        ("torcpy", 2, 8, 1, "torcpy 2N/8P (stealing=1)", COLORS["accent_dark"], "s", "-"),
        ("torcpy", 2, 8, 0, "torcpy 2N/8P (stealing=0)", COLORS["mute"], "s", "--"),
        ("torcpy", 2, 16, 1, "torcpy 2N/16P (stealing=1)", COLORS["purple"], "D", "-"),
        ("multiprocessing", 1, 8, 0, "multiprocessing 1N/8W", COLORS["green"], "^", "-."),
    ]
    plotted = 0
    for lib, nodes, mp_p, steal, label, color, marker, ls in specs:
        s = sub[
            (sub["library"] == lib)
            & (sub["nodes"] == nodes)
            & (sub["mpi_procs"] == mp_p)
            & (sub["torcpy_stealing"] == steal)
        ].sort_values("chunksize")
        if len(s) < 2:
            continue
        ax.plot(
            s["chunksize"],
            s[time_col],
            label=label,
            color=color,
            marker=marker,
            linestyle=ls,
            linewidth=2.2,
            markersize=7,
        )
        plotted += 1

    if plotted == 0:
        plt.close(fig)
        return

    ax.set_title(f"Wpływ chunksize — Nierówny map ({psize}, {agg})")
    ax.set_xlabel("chunksize (liczba zadań w jednej porcji)")
    ax.set_ylabel(f"Czas całkowity ({agg}) [s]")
    ax.set_xticks(sorted(sub["chunksize"].unique()))
    ax.grid(True)
    ax.legend(fontsize=9.2)

    out_path = out_dir / "impact_chunksize.png"
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
    print(f"[PLOT] Zapisano: {out_path}")


def plot_overhead_breakdown(summary: pd.DataFrame, out_dir: Path) -> None:
    sub = summary[
        (summary["stage"].isin(["stage1", "manual", "smoke"]))
        & (summary["chunksize"] == 1)
        & (summary["torcpy_workers"] == 1)
        & (summary["effective_workers"].isin([4, 8, 16]))
    ].copy()
    if sub.empty:
        print("[SKIP] Brak danych do wykresu dispatch vs compute.")
        return

    benchmarks = [b for b in ("uneven_map", "fibonacci") if b in sub["benchmark"].unique()]
    fig, axes = plt.subplots(1, len(benchmarks), figsize=(6.5 * len(benchmarks), 5.0), dpi=160)
    if len(benchmarks) == 1:
        axes = [axes]

    for ax, bench in zip(axes, benchmarks):
        bsub = sub[sub["benchmark"] == bench]
        psize = _select_main_problem_size(bsub)
        bsub = bsub[bsub["problem_size"] == psize]
        # Preferuj 8 workerów jeśli dostępne, inaczej najwyższą liczbę
        target_w = 8 if 8 in bsub["effective_workers"].values else int(bsub["effective_workers"].max())
        bsub = bsub[bsub["effective_workers"] == target_w].copy()
        if bsub.empty:
            continue

        bsub["cfg"] = bsub.apply(
            lambda r: f"{r['library']}\n({int(r['nodes'])}N, s={int(r['torcpy_stealing'])})", axis=1
        )
        bsub = bsub.sort_values("total_median_s")
        x = np.arange(len(bsub))

        ax.bar(x, bsub["compute_median_s"], label="Obliczenia + oczekiwanie (compute)", color=COLORS["accent"])
        ax.bar(
            x,
            bsub["dispatch_median_s"],
            bottom=bsub["compute_median_s"],
            label="Narzut rozdawania (dispatch)",
            color=COLORS["ink"],
        )
        pretty = "Nierówny map" if bench == "uneven_map" else "Fibonacci"
        ax.set_title(f"Narzut rozdawania vs obliczenia — {pretty} (W={target_w})")
        ax.set_xticks(x)
        ax.set_xticklabels(bsub["cfg"], fontsize=8.8)
        ax.set_ylabel("Mediana czasu [s]")
        ax.grid(True, axis="y")
        ax.legend()

    out_path = out_dir / "overhead_dispatch_vs_compute.png"
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
    print(f"[PLOT] Zapisano: {out_path}")


def plot_stage3_tuning(summary: pd.DataFrame, out_dir: Path, agg: str) -> None:
    s3 = summary[(summary["stage"] == "stage3") & (summary["library"] == "torcpy")].copy()
    if s3.empty:
        print("[INFO] Brak jeszcze danych z Etapu 3 (strojenie) — wykres domyślne vs strojenie zostanie wygenerowany po uruchomieniu run_stage3_tuning.sh.")
        return

    time_col = "total_median_s" if agg == "median" else "total_mean_s"
    benchmarks = [b for b in ("uneven_map", "fibonacci") if b in s3["benchmark"].unique()]
    if not benchmarks:
        return

    fig, axes = plt.subplots(1, len(benchmarks), figsize=(6.5 * len(benchmarks), 5.2), dpi=160)
    if len(benchmarks) == 1:
        axes = [axes]

    for ax, bench in zip(axes, benchmarks):
        bsub = s3[s3["benchmark"] == bench]
        psize = _select_main_problem_size(bsub)
        bsub = bsub[bsub["problem_size"] == psize]

        records = []
        for (nodes, mp_p), grp in bsub.groupby(["nodes", "mpi_procs"]):
            default_rows = grp[
                (grp["torcpy_stealing"] == 0)
                & (grp["chunksize"] == 1)
                & np.isclose(grp["server_yieldtime"], 0.01)
                & np.isclose(grp["worker_yieldtime"], 0.01)
            ]
            tuned_rows = grp[grp["torcpy_stealing"] == 1]
            if default_rows.empty or tuned_rows.empty:
                continue
            def_row = default_rows.iloc[0]
            best_row = tuned_rows.sort_values(time_col).iloc[0]
            records.append(
                {
                    "label": f"{int(nodes)}N/{int(mp_p)}P",
                    "default_speedup": float(def_row["speedup"]),
                    "tuned_speedup": float(best_row["speedup"]),
                    "best_desc": (
                        f"c={int(best_row['chunksize'])}, "
                        f"sy={best_row['server_yieldtime']:g}, "
                        f"wy={best_row['worker_yieldtime']:g}"
                    ),
                }
            )

        if not records:
            ax.set_visible(False)
            continue

        rdf = pd.DataFrame(records)
        x = np.arange(len(rdf))
        w = 0.35
        ax.bar(x - w / 2, rdf["default_speedup"], w, label="Domyślne torcpy (s=0, c=1, yt=0.01)", color=COLORS["mute"])
        ax.bar(x + w / 2, rdf["tuned_speedup"], w, label="Po strojeniu (najlepsza kombinacja)", color=COLORS["accent"])

        for idx, row in rdf.iterrows():
            ax.text(
                x[idx] + w / 2,
                row["tuned_speedup"] * 1.03,
                row["best_desc"],
                ha="center",
                va="bottom",
                fontsize=8.0,
                color=COLORS["accent_dark"],
            )

        pretty = "Nierówny map" if bench == "uneven_map" else "Fibonacci"
        ax.set_title(f"Etap 3: domyślne vs po strojeniu — {pretty}")
        ax.set_xticks(x)
        ax.set_xticklabels(rdf["label"])
        ax.set_xlabel("Konfiguracja (węzły / procesy MPI)")
        ax.set_ylabel("Speedup ($T_1 / T$)")
        ax.grid(True, axis="y")
        ax.legend()

    out_path = out_dir / "stage3_default_vs_tuned.png"
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
    print(f"[PLOT] Zapisano: {out_path}")


def main() -> None:
    args = parse_args()
    _configure_style()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    df = load_data(args.input, include_smoke=args.include_smoke)
    baselines = compute_baselines(df, agg=args.agg)
    summary = aggregate_summary(df, baselines=baselines, agg=args.agg)

    table_path = args.output_dir / "summary_table.csv"
    summary.to_csv(table_path, index=False)
    print(f"[TABLE] Zapisano podsumowanie: {table_path} ({len(summary)} konfiguracji)")

    plot_speedup(summary, "uneven_map", args.output_dir, args.agg)
    plot_speedup(summary, "fibonacci", args.output_dir, args.agg)
    plot_stealing_impact(summary, args.output_dir, args.agg)
    plot_workers_gil_impact(summary, args.output_dir, args.agg)
    plot_chunksize_impact(summary, args.output_dir, args.agg)
    plot_overhead_breakdown(summary, args.output_dir)
    plot_stage3_tuning(summary, args.output_dir, args.agg)


if __name__ == "__main__":
    main()
