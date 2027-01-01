#!/usr/bin/env python3
"""Generuje wykresy SVG i tabele z results/ i wstawia je do prezentacja-2.md.

Podmienia tylko fragmenty między <!-- gen:nazwa --> a <!-- /gen:nazwa -->.
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RES = ROOT / "results"
SLIDES = ROOT / "prezentacja-2.md"


def read(name):
    with open(RES / name, newline="") as f:
        return list(csv.DictReader(f))


def num(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


MAP = read("b1_b2_map.csv")
SEQ = next(float(r["median_s"]) for r in MAP if r["method"] == "seq")


def speedups(method):
    return [(int(r["workers"]), SEQ / float(r["median_s"])) for r in MAP if r["method"] == method]


def tuned():
    """torcpy po strojeniu: chunksize=10, yieldtime=0.0001 (16-96 procesów)."""
    return [(int(r["workers"]), SEQ / float(r["median_s"]))
            for r in read("b1_tuned.csv") if r["method"] == "torcpy_c10_y0.0001"]


def speedup_chart(series):
    W, H, L, R, T, B = 850, 470, 62, 140, 18, 62
    xmax, ymax = 96, 100
    X = lambda v: L + v / xmax * (W - L - R)
    Y = lambda v: H - B - v / ymax * (H - T - B)
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
    for v in range(0, ymax + 1, 20):
        o.append(f'<line x1="{L-5}" y1="{Y(v):.1f}" x2="{L}" y2="{Y(v):.1f}" class="ln"/>'
                 f'<text x="{L-10}" y="{Y(v)+6:.1f}" text-anchor="end" class="txm">{v}</text>')
    for v in (1, 8, 16, 32, 48, 64, 80, 96):
        o.append(f'<line x1="{X(v):.1f}" y1="{H-B}" x2="{X(v):.1f}" y2="{H-B+5}" class="ln"/>'
                 f'<text x="{X(v):.1f}" y="{H-B+24}" text-anchor="middle" class="txm">{v}</text>')
    o.append(f'<line x1="{L}" y1="{H-B}" x2="{W-R}" y2="{H-B}" class="ln"/>'
             f'<line x1="{L}" y1="{T}" x2="{L}" y2="{H-B}" class="ln"/>'
             f'<text x="{(L+W-R)/2:.0f}" y="{H-8}" text-anchor="middle" class="txm">liczba workerów</text>'
             f'<text transform="translate(16,{(T+H-B)/2:.0f}) rotate(-90)" text-anchor="middle" class="txm">speedup</text>'
             f'<line x1="{X(0):.1f}" y1="{Y(0):.1f}" x2="{X(xmax):.1f}" y2="{Y(xmax):.1f}" class="lnd"/>'
             f'<text x="{X(xmax)+10:.1f}" y="{Y(xmax)+6:.1f}" class="txm">ideał</text>')
    for name, line, mark, pts, dx, dy, anchor in series:
        path = " ".join(f"{'M' if i == 0 else 'L'}{X(n):.1f} {Y(s):.1f}" for i, (n, s) in enumerate(pts))
        o.append(f'<path d="{path}" class="{line}"/>')
        for n, s in pts:
            if mark == "square":
                o.append(f'<rect x="{X(n)-5:.1f}" y="{Y(s)-5:.1f}" width="10" height="10" class="bx"/>')
            else:
                o.append(f'<circle cx="{X(n):.1f}" cy="{Y(s):.1f}" r="5" class="{mark}"/>')
        n, s = pts[-1]
        cls = "txa" if line == "lna" else "tx"
        o.append(f'<text x="{X(n)+dx:.1f}" y="{Y(s)+dy:.1f}" text-anchor="{anchor}" class="{cls} hl">{name}</text>')
    o.append("</svg>")
    return "\n".join(o)


def chart_torcpy():
    return speedup_chart([
        ("domyślnie", "lng", "bx", speedups("torcpy_uniform_stealFalse"), 12, 6, "start"),
        ("po strojeniu", "lna", "bxf", tuned(), 12, 6, "start"),
    ])


def chart_libs():
    return speedup_chart([
        ("multiprocessing", "lng", "bx", speedups("multiprocessing"), 12, 18, "start"),
        ("mpi4py.futures", "lng", "square", speedups("mpi4py.futures"), 12, 6, "start"),
        ("torcpy", "lna", "bxf", tuned(), 12, 6, "start"),
    ])


def tuning_table():
    d = {r["method"]: float(r["median_s"]) for r in read("b1_tuned.csv") if r["workers"] == "96"}
    default = next(float(r["median_s"]) for r in MAP
                   if r["method"] == "torcpy_uniform_stealFalse" and r["workers"] == "96")
    rows = [("domyślny", "1", "0,01 s", default),
            ("próba 1", "1", "0,001 s", d["torcpy_c1_y0.001"]),
            ("próba 2", "1", "0,0001 s", d["torcpy_c1_y0.0001"]),
            ("próba 3", "10", "0,001 s", d["torcpy_c10_y0.001"]),
            ("po strojeniu", "10", "0,0001 s", d["torcpy_c10_y0.0001"])]
    o = ['<table>', '<tr><th>wariant</th><th>chunksize</th><th>yieldtime</th><th>czas</th></tr>']
    for name, chunk, sleep, t in rows:
        cls = ' class="me"' if name == "po strojeniu" else ""
        o.append(f"<tr{cls}><td>{name}</td><td>{chunk}</td><td>{sleep}</td><td>{num(t, 3)} s</td></tr>")
    o.append("</table>")
    return "\n".join(o)


def steal_times():
    d = {r["method"]: r for r in read("b3_stealing.csv")}
    o = ['<table>', '<tr><th>obciążenie, 8 workerów</th><th>stealing wył.</th><th>stealing wł.</th><th>przyspieszenie</th></tr>']
    for key, label in (("skew8", "skew8"), ("rand", "rand")):
        off = float(d[f"torcpy_{key}_stealFalse"]["median_s"])
        on = float(d[f"torcpy_{key}_stealTrue"]["median_s"])
        o.append(f'<tr><td>{label}</td><td>{num(off)} s</td><td>{num(on)} s</td><td>{num(off/on)}×</td></tr>')
    o.append("</table>")
    return "\n".join(o)


def tasks_per_process():
    log = (RES / "b3_logs.txt").read_text()
    blocks = re.split(r"^=== (\w+) steal=(\w+) ===$", log, flags=re.M)
    data = {}
    for i in range(1, len(blocks), 3):
        found = re.findall(r"node\[(\d+)\]: created=\d+, executed=(\d+)", blocks[i + 2])
        data[(blocks[i], blocks[i + 1])] = [int(v) for _, v in sorted(found, key=lambda t: int(t[0]))]
    o = []
    for steal, title in (("False", "skew8, stealing wył."), ("True", "skew8, stealing wł.")):
        vals = data[("skew8", steal)]
        o.append(f'<div class="box{" acc" if steal == "True" else ""}"><h3>{title}</h3>')
        o.append('<svg viewBox="0 0 500 190" xmlns="http://www.w3.org/2000/svg">')
        o.append('<line x1="6" y1="150" x2="494" y2="150" class="ln"/>')
        for p, v in enumerate(vals):
            x, h = 14 + p * 60, v * 1.3
            o.append(f'<rect x="{x}" y="{150-h:.1f}" width="44" height="{h:.1f}" rx="4" class="bxf"/>'
                     f'<text x="{x+22}" y="{142-h:.1f}" text-anchor="middle" class="tx">{v}</text>'
                     f'<text x="{x+22}" y="172" text-anchor="middle" class="txm">{p}</text>')
        o.append('</svg></div>')
    return "\n".join(o)


def fib_table():
    rows = read("b4_fib.csv")
    t = {(int(r["cutoff"]), r["stealing"], int(r["workers"])): float(r["median_s"]) for r in rows}
    workers = sorted({k[2] for k in t})
    o = ['<table>', '<tr><th>próg, stealing</th>' + "".join(f"<th>{w}<small>workerów</small></th>" if w > 4 else
         f"<th>{w}<small>{'worker' if w == 1 else 'workery'}</small></th>" for w in workers) + "</tr>"]
    for steal, label, cls in (("False", "wył.", ""), ("True", "wł.", ' class="me"')):
        for c in sorted({k[0] for k in t}):
            o.append(f"<tr{cls}><td>{c}, {label}</td>" + "".join(f"<td>{num(t[(c, steal, w)])}</td>" for w in workers) + "</tr>")
    o.append("</table>")
    return "\n".join(o)


BLOCKS = {
    "speedup-torcpy": chart_torcpy,
    "speedup-libs": chart_libs,
    "tuning": tuning_table,
    "steal-times": steal_times,
    "steal-tasks": tasks_per_process,
    "fib": fib_table,
}


def main():
    text = SLIDES.read_text()
    for name, fn in BLOCKS.items():
        pat = re.compile(rf"(<!-- gen:{name} -->\n).*?(<!-- /gen:{name} -->)", re.S)
        text, n = pat.subn(lambda m: m.group(1) + fn() + "\n" + m.group(2), text)
        if n != 1:
            raise SystemExit(f"brak znacznika gen:{name}")
    SLIDES.write_text(text)


if __name__ == "__main__":
    main()
