"""Comparison table: CDEF's published Tables I-II (15 methods + CDEF) next to our reproduction and the proposed method.
Writes docs/paper/results_comparison.md. Ranks are among the published methods plus the proposed one."""
import csv
from pathlib import Path
import numpy as np

METRICS = ["UCIQE", "FDUM", "CEIQ", "CCF", "URanker"]
DATASETS = ["EUVP", "UIEB", "C60", "UCCS"]
pub, groups = {}, {}
for r in csv.reader(l for l in open("docs/paper/cdef_published_tables.csv") if not l.startswith("#")):
    if r[0] == "method":
        continue
    pub.setdefault(r[0], {})[r[2]] = dict(zip(DATASETS, map(float, r[3:])))
    groups[r[0]] = r[1]


def ours(m):
    out = {}
    for k in METRICS:
        out[k] = {d: np.mean([float(r[k]) for r in csv.DictReader(open(f"results/scores/{m}_{d}.csv"))]) for d in DATASETS}
    return out


rows = dict(pub)
rows["Your CDEF (reproduction)"] = ours("cdef_paper")
rows["Proposed (LC fix + local contrast)"] = ours("ext_icsp_max06_lcout")
groups["Your CDEF (reproduction)"] = groups["Proposed (LC fix + local contrast)"] = "ours"
ranked = [m for m in rows if m not in ("Raw", "Your CDEF (reproduction)")]

lines = ["# Comparison with the methods in CDEF's Tables I-II", "",
         "Published values are as printed in CDEF (Yuan et al., JOE 2025); they were not recomputed here. The",
         "last two rows are this project's runs on the same four test sets. The comparison relies on the",
         "reproduction matching the paper (URanker within 1.6% on every set; the other metrics within 3.4%,",
         "except FDUM on UCCS, +9.2%), so read the proposed row against **both** CDEF rows.",
         "Bold = best of the published methods and the proposed one; (n) = rank of the proposed method out of",
         f"{len(ranked)}. CDEF's Fig. 8 argues that UCIQE and FDUM reward over-enhancement; URanker is the main metric.", ""]
for d in DATASETS:
    lines += [f"## {d}", "", "| Method | Group | " + " | ".join(METRICS) + " |", "|---|---|" + "---|" * len(METRICS)]
    best = {k: max(rows[m][k][d] for m in ranked) for k in METRICS}
    for m in rows:
        cells = []
        for k in METRICS:
            v = rows[m][k][d]
            s = f"{v:.4f}"
            if m in ranked and np.isclose(v, best[k]):
                s = f"**{s}**"
            if m == "Proposed (LC fix + local contrast)":
                s += f" ({1 + sum(rows[o][k][d] > v for o in ranked)})"
            cells.append(s)
        lines.append(f"| {m} | {groups[m]} | " + " | ".join(cells) + " |")
    lines.append("")
Path("docs/paper/results_comparison.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
