"""CLAHE ablation on a 371-image sample: MLLE's local contrast step vs CLAHE, both on L* of the fused output.

Sample: every 5th image of UIEB, EUVP and UCCS and every 2nd of C60 (sorted by path), 371 images, scored as
the methods ext_clahe_output_s371 and ext_icsp_clahe_s371. The other versions are their full-set scores
restricted to the same images. Paired Wilcoxon signed-rank (two-sided) over the pooled sample, Holm-corrected
over the metrics of each comparison. Writes docs/paper/results_clahe.md.
"""
import csv
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon

METRICS = ["UCIQE", "FDUM", "CEIQ", "CCF", "URanker"]
DATASETS = ["UIEB", "C60", "EUVP", "UCCS"]
M = {"cdef_paper": "Your CDEF",
     "ext_lc_output_std": "+ MLLE local contrast (output)", "ext_clahe_output_s371": "+ CLAHE (output)",
     "ext_icsp_max06": "+ LC fix", "ext_icsp_max06_lcout": "+ LC fix + MLLE local contrast (proposed)",
     "ext_icsp_clahe_s371": "+ LC fix + CLAHE (output)"}
COMPARISONS = [("ext_lc_output_std", "ext_clahe_output_s371"), ("ext_icsp_max06_lcout", "ext_icsp_clahe_s371"),
               ("ext_clahe_output_s371", "cdef_paper"), ("ext_icsp_clahe_s371", "ext_icsp_max06")]


def scores(m):
    return {(d, Path(r["image"]).stem): {k: float(r[k]) for k in METRICS}
            for d in DATASETS for r in csv.DictReader(open(f"results/scores/{m}_{d}.csv"))}


S = {m: scores(m) for m in M}
keys = sorted(S["ext_icsp_clahe_s371"])
assert len(keys) == 371 and set(keys) == set(S["ext_clahe_output_s371"]), len(keys)
for m in M:
    assert all(k in S[m] for k in keys), m


def holm(ps):
    order = np.argsort(ps); adj = np.empty(len(ps)); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i])); adj[i] = run
    return adj


lines = ["> **Not in the paper** (decision 2026-11-29). Kept for the review response if a reviewer asks for CLAHE.", "",
         "# CLAHE ablation (371-image sample)", "",
         "MLLE's locally adaptive contrast step vs CLAHE (Zuiderveld 1994; scikit-image / MATLAB adapthisteq",
         "defaults: 8 x 8 tiles, clip limit 0.01, 256 bins), both on CIELAB L* of the fused output. Sample: every",
         "5th image of UIEB, EUVP, UCCS and every 2nd of C60 (178 + 30 + 103 + 60 = 371). In brackets the change",
         "vs your CDEF on these images. CLAHE outputs were made by applying the step to the saved outputs",
         "(`post_local_contrast.py`; equal to the pipeline up to 8-bit rounding).", "",
         "| Version | " + " | ".join(METRICS) + " | URanker improved |", "|---|" + "---|" * (len(METRICS) + 1)]
for m, name in M.items():
    cells = []
    for k in METRICS:
        a = np.mean([S[m][i][k] for i in keys]); b = np.mean([S["cdef_paper"][i][k] for i in keys])
        cells.append(f"{a:.4f}" + ("" if m == "cdef_paper" else f" ({100 * (a / b - 1):+.1f}%)"))
    win = "-" if m == "cdef_paper" else f"{100 * np.mean([S[m][i]['URanker'] > S['cdef_paper'][i]['URanker'] for i in keys]):.0f}%"
    lines.append(f"| {name} | " + " | ".join(cells) + f" | {win} |")

lines += ["", "## Per dataset, URanker (mean)", "", "| Version | " + " | ".join(DATASETS) + " |", "|---|" + "---|" * len(DATASETS)]
for m, name in M.items():
    lines.append(f"| {name} | " + " | ".join(f"{np.mean([S[m][i]['URanker'] for i in keys if i[0] == d]):.4f}" for d in DATASETS) + " |")

lines += ["", "## Paired tests (pooled sample, two-sided Wilcoxon, Holm over the 5 metrics of each comparison)", "",
          "| Comparison | " + " | ".join(METRICS) + " |", "|---|" + "---|" * len(METRICS)]
for m, base in COMPARISONS:
    diffs = [np.array([S[m][i][k] - S[base][i][k] for i in keys]) for k in METRICS]
    p = holm(np.array([wilcoxon(x).pvalue if np.any(x) else 1.0 for x in diffs]))
    cells = [f"{np.median(x):+.3f}, {100 * np.mean(x > 0):.0f}% {'**' if q < 0.01 else '*' if q < 0.05 else 'n.s.'}"
             for x, q in zip(diffs, p)]
    lines.append(f"| {M[m]} vs {M[base]} | " + " | ".join(cells) + " |")
lines += ["", "Cells: median paired change, share of images where the first is higher, Holm-adjusted significance",
          "(** p < 0.01, * p < 0.05).", ""]
out = Path("docs/paper/results_clahe.md")
notes = out.read_text(encoding="utf-8") if out.exists() else ""
notes = notes[notes.index("## Artifacts"):] if "## Artifacts" in notes else ""  # hand-written notes are kept
out.write_text("\n".join(lines) + ("\n" + notes if notes else ""), encoding="utf-8")
print("\n".join(lines))
