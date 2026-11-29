"""LaTeX tables for the draft, generated from the result files so no number is typed by hand.
Writes docs/paper/draft/tab_*.tex. Run from the project root."""
import csv
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon

METRICS = ["UCIQE", "FDUM", "CEIQ", "CCF", "URanker"]
DATASETS = ["UIEB", "C60", "EUVP", "UCCS"]
OUT = Path("docs/paper/draft")


def scores(m, d):
    return {Path(r["image"]).stem: {k: float(r[k]) for k in METRICS} for r in csv.DictReader(open(f"results/scores/{m}_{d}.csv"))}


def pct(a, b):
    v = round(100 * (a / b - 1), 1)
    return f"{v:+.1f}" if v != 0 else "0.0"


def mean(m, d, k, keys=None):
    s = scores(m, d)
    keys = keys or sorted(s)
    return float(np.mean([s[i][k] for i in keys]))


pub = {}
groups = {}
for r in csv.reader(l for l in open("docs/paper/cdef_published_tables.csv") if not l.startswith("#")):
    if r[0] == "method":
        continue
    pub.setdefault(r[0], {})[r[2]] = dict(zip(["EUVP", "UIEB", "C60", "UCCS"], map(float, r[3:])))
    groups[r[0]] = r[1]

# 1. Comparison with the published methods (one table per metric block, all four sets).
ours = {"CDEF (ours)": "cdef_paper", "Proposed": "ext_icsp_max06_lcout"}
rows = {m: {k: {d: pub[m][k][d] for d in DATASETS} for k in METRICS} for m in pub if m != "Raw"}
for name, m in ours.items():
    rows[name] = {k: {d: mean(m, d, k) for d in DATASETS} for k in METRICS}
ranked = [m for m in rows if m != "CDEF (ours)"]
fmt = {"UCIQE": "{:.4f}", "FDUM": "{:.4f}", "CEIQ": "{:.4f}", "CCF": "{:.2f}", "URanker": "{:.4f}"}
for part, mets in (("a", ["UCIQE", "FDUM", "CEIQ"]), ("b", ["CCF", "URanker"])):
    L = [r"\begin{tabular}{l" + "cccc" * len(mets) + "}", r"\toprule",
         " & " + " & ".join(rf"\multicolumn{{4}}{{c}}{{{k}}}" for k in mets) + r" \\",
         " & ".join([""] + DATASETS * len(mets)) + r" \\", r"\midrule"]
    for i, m in enumerate(rows):
        if i == 9 or m == "CDEF (paper)":
            L.append(r"\midrule")
        cells = []
        for k in mets:
            for d in DATASETS:
                v = rows[m][k][d]
                s = fmt[k].format(v)
                if m in ranked and np.isclose(v, max(rows[o][k][d] for o in ranked)):
                    s = rf"\textbf{{{s}}}"
                cells.append(s)
        name = {"CDEF (paper)": "CDEF [published]"}.get(m, m)
        L.append(name + " & " + " & ".join(cells) + r" \\")
    L += [r"\bottomrule", r"\end{tabular}"]
    (OUT / f"tab_comparison_{part}.tex").write_text("\n".join(L) + "\n", encoding="utf-8")

# 2. 2x2 ablation on the full sets (URanker and CCF/CEIQ, change vs our CDEF, share improved).
V = [("CDEF (ours)", "cdef_paper"), ("+ illumination step", "ext_icsp_max06"),
     ("+ local contrast step", "ext_lc_output_std"), ("+ both (proposed)", "ext_icsp_max06_lcout")]
L = [r"\begin{tabular}{l" + "c" * len(DATASETS) * 2 + "}", r"\toprule",
     " & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{d} ({len(scores('cdef_paper', d))})}}" for d in DATASETS) + r" \\",
     " & " + " & ".join(["URanker", "improved"] * len(DATASETS)) + r" \\", r"\midrule"]
for name, m in V:
    cells = []
    for d in DATASETS:
        a, b = scores(m, d), scores("cdef_paper", d)
        keys = sorted(b)
        ua = np.mean([a[i]["URanker"] for i in keys]); ub = np.mean([b[i]["URanker"] for i in keys])
        if m == "cdef_paper":
            cells += [f"{ua:.3f}", "--"]
        else:
            cells += [f"{ua:.3f} ({pct(ua, ub)}\\%)", f"{100 * np.mean([a[i]['URanker'] > b[i]['URanker'] for i in keys]):.0f}\\%"]
    L.append(name + " & " + " & ".join(cells) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
(OUT / "tab_ablation_uranker.tex").write_text("\n".join(L) + "\n", encoding="utf-8")

L = [r"\begin{tabular}{ll" + "c" * len(METRICS) + "}", r"\toprule", "Set & Version & " + " & ".join(METRICS) + r" \\", r"\midrule"]
for d in DATASETS:
    b = scores("cdef_paper", d); keys = sorted(b)
    for j, (name, m) in enumerate(V):
        a = scores(m, d)
        cells = []
        for k in METRICS:
            ma = np.mean([a[i][k] for i in keys]); mb = np.mean([b[i][k] for i in keys])
            s = fmt[k].format(ma)
            if m != "cdef_paper":
                p = wilcoxon([a[i][k] - b[i][k] for i in keys]).pvalue
                s += f" ({pct(ma, mb)}\\%{'' if p < 0.01 else '$^\\dagger$'})"
            cells.append(s)
        L.append((d if j == 0 else "") + " & " + name + " & " + " & ".join(cells) + r" \\")
    L.append(r"\midrule" if d != DATASETS[-1] else r"\bottomrule")
L += [r"\end{tabular}"]
(OUT / "tab_ablation_full.tex").write_text("\n".join(L) + "\n", encoding="utf-8")

# 3. Reproduction: raw row and our CDEF vs published.
L = [r"\begin{tabular}{ll" + "c" * len(METRICS) + "}", r"\toprule", "Set & Row & " + " & ".join(METRICS) + r" \\", r"\midrule"]
for d in DATASETS:
    for j, (lab, m, pm) in enumerate([("Raw, published", None, "Raw"), ("Raw, ours", "raw", None),
                                       ("CDEF, published", None, "CDEF (paper)"), ("CDEF, ours", "cdef_paper", None)]):
        cells = [fmt[k].format(pub[pm][k][d] if m is None else mean(m, d, k)) for k in METRICS]
        L.append((d if j == 0 else "") + " & " + lab + " & " + " & ".join(cells) + r" \\")
    L.append(r"\midrule" if d != DATASETS[-1] else r"\bottomrule")
L += [r"\end{tabular}"]
(OUT / "tab_reproduction.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
print("tables written:", sorted(p.name for p in OUT.glob("tab_*.tex")))
