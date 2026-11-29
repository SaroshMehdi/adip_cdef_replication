"""Paper statistics on the full datasets (1,765 images), no-reference metrics only.

1. 2x2 ablation: your CDEF, + LC fix, + local contrast on output, both. Means and % change vs your CDEF.
2. Paired Wilcoxon signed-rank tests vs your CDEF per dataset and metric (two-sided), with Holm
   correction over all tests of a method, the share of images improved and the median paired change.
3. The same for the final method vs each single extension (does combining help?). CLAHE: see clahe_stats.py.
Writes docs/paper/results_ablation.md and docs/paper/results_significance.csv.
"""
import csv, sys
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon

METRICS = ["UCIQE", "FDUM", "CEIQ", "CCF", "URanker"]
DATASETS = ["UIEB", "C60", "EUVP", "UCCS"]
M = {"cdef_paper": "Your CDEF", "ext_icsp_max06": "+ LC fix (ICSP illumination)",
     "ext_lc_output_std": "+ Local contrast (output)", "ext_icsp_max06_lcout": "+ Both (proposed)"}
PAPER = {}
for r in csv.reader(open("docs/paper/cdef_published_tables.csv")):
    if r and not r[0].startswith("#") and r[0] == "CDEF (paper)":
        PAPER[r[2]] = dict(zip(["EUVP", "UIEB", "C60", "UCCS"], map(float, r[3:])))


def table(m, d):
    return {r["image"]: {k: float(r[k]) for k in METRICS} for r in csv.DictReader(open(f"results/scores/{m}_{d}.csv"))}


T = {(m, d): table(m, d) for m in M for d in DATASETS}
for (m, d), t in T.items():
    assert len(t) == len(T[("cdef_paper", d)]), (m, d, len(t))
    assert not any(np.isnan(v) for row in t.values() for v in row.values()), (m, d)


def holm(ps):
    order = np.argsort(ps); adj = np.empty(len(ps)); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i])); adj[i] = run
    return adj


lines = ["# Results: 2x2 ablation on the full datasets", "",
         "Mean scores; in brackets the change vs your CDEF on the same images. No-reference metrics only.", ""]
for d in DATASETS:
    lines += [f"## {d} ({len(T[('cdef_paper', d)])} images)", "",
              "| Version | " + " | ".join(METRICS) + " | URanker improved |", "|---|" + "---|" * (len(METRICS) + 1)]
    lines.append("| CDEF (published) | " + " | ".join(f"{PAPER[k][d]:.4f}" for k in METRICS) + " | - |")
    keys = sorted(T[("cdef_paper", d)])
    for m, name in M.items():
        cells = []
        for k in METRICS:
            a = np.mean([T[(m, d)][i][k] for i in keys]); b = np.mean([T[("cdef_paper", d)][i][k] for i in keys])
            cells.append(f"{a:.4f}" + ("" if m == "cdef_paper" else f" ({100 * (a / b - 1):+.1f}%)"))
        win = "-" if m == "cdef_paper" else f"{100 * np.mean([T[(m, d)][i]['URanker'] > T[('cdef_paper', d)][i]['URanker'] for i in keys]):.0f}%"
        lines.append(f"| {name} | " + " | ".join(cells) + f" | {win} |")
    lines.append("")

rows = []
COMPARISONS = [(m, "cdef_paper") for m in list(M)[1:]] + [
    ("ext_icsp_max06_lcout", "ext_icsp_max06"), ("ext_icsp_max06_lcout", "ext_lc_output_std")]  # does combining help?
for m, base in COMPARISONS:
    tests = []
    for d in DATASETS:
        keys = sorted(T[(base, d)])
        for k in METRICS:
            diff = np.array([T[(m, d)][i][k] - T[(base, d)][i][k] for i in keys])
            p = wilcoxon(diff, zero_method="wilcox", alternative="two-sided").pvalue if np.any(diff) else 1.0
            tests.append([M[m], M[base], d, k, len(keys), float(np.median(diff)), float(100 * np.mean(diff > 0)), p])
    for t, a in zip(tests, holm(np.array([t[-1] for t in tests]))):
        rows.append(t + [float(a)])
with open("docs/paper/results_significance.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["method", "vs", "dataset", "metric", "n", "median_paired_change", "pct_images_improved", "p_wilcoxon", "p_holm"])
    for r in rows:
        w.writerow(r[:5] + [f"{r[5]:.4f}", f"{r[6]:.1f}", f"{r[7]:.3g}", f"{r[8]:.3g}"])

lines += ["# Significance (paired Wilcoxon signed-rank, two-sided, Holm-corrected per comparison)", "",
          "| Comparison | Dataset | " + " | ".join(METRICS) + " |", "|---|---|" + "---|" * len(METRICS)]
for comp in dict.fromkeys((r[0], r[1]) for r in rows):
    for d in DATASETS:
        cell = []
        for k in METRICS:
            r = next(r for r in rows if (r[0], r[1]) == comp and r[2] == d and r[3] == k)
            star = "**" if r[8] < 0.01 else ("*" if r[8] < 0.05 else "n.s.")
            cell.append(f"{r[5]:+.3f}, {r[6]:.0f}% {star}")
        lines.append(f"| {comp[0]} vs {comp[1]} | {d} | " + " | ".join(cell) + " |")
lines += ["", "Cells: median paired change, share of images improved, Holm-adjusted significance (** p < 0.01, * p < 0.05).", ""]
Path("docs/paper/results_ablation.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
