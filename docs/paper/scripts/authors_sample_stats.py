"""The authors' CDEF code (bilityniu/CDEF, run unchanged through comparison/cdef_authors.m) vs our CDEF and the
proposed method on the 141-image sample. Scores, paired tests, per-dataset means next to the published CDEF,
pixel agreement with ours, pale cyan-white and blown shares. Writes docs/paper/results_authors_code.md.
"""
import csv
from pathlib import Path
import numpy as np, cv2
from scipy.stats import wilcoxon

METRICS = ["UCIQE", "FDUM", "CEIQ", "CCF", "URanker"]
DATASETS = ["UIEB", "C60", "EUVP", "UCCS"]
M = {"cdef_authors_s141": "CDEF, authors' code", "cdef_paper": "CDEF, ours", "ext_icsp_max06_lcout": "Proposed"}


def scores(m):
    return {(d, Path(r["image"]).stem): {k: float(r[k]) for k in METRICS}
            for d in DATASETS for r in csv.DictReader(open(f"results/scores/{m}_{d}.csv"))}


S = {m: scores(m) for m in M}
keys = sorted(S["cdef_authors_s141"])
assert len(keys) == 141 and all(k in S[m] for m in M for k in keys)
pub = {}
for r in csv.reader(l for l in open("docs/paper/cdef_published_tables.csv") if not l.startswith("#")):
    if r[0] == "CDEF (paper)":
        pub[r[2]] = dict(zip(["EUVP", "UIEB", "C60", "UCCS"], map(float, r[3:])))


def read(m, d, s):
    return cv2.cvtColor(cv2.imread(str(next((Path("outputs") / m / d).rglob(s + ".png")))), cv2.COLOR_BGR2RGB) / 255.0


px = {m: [] for m in M}; diff = []
for d, s in keys:
    ims = {m: read(m, d, s) for m in M}
    for m, im in ims.items():
        px[m].append((100 * ((im[..., 1] > 0.97) & (im[..., 2] > 0.97) & (im[..., 0] < 0.85)).mean(), 100 * (im.min(2) >= 250 / 255).mean()))
    a, b = ims["cdef_authors_s141"], ims["cdef_paper"]
    diff.append(255 * np.abs(a - b).mean() if a.shape == b.shape else np.nan)
px = {m: np.array(v) for m, v in px.items()}; diff = np.array(diff)

L = ["# The authors' CDEF code on the 141-image sample", "",
     "The authors' released MATLAB code (github.com/bilityniu/CDEF, `demo_img.m`, unchanged; called through",
     "`comparison/cdef_authors.m`) on the same 141 images as our sample runs, scored with the same metric code.", "",
     "## Means over the 141 images", "",
     "| Version | " + " | ".join(METRICS) + " | Pale cyan-white % | Blown % | Images > 0.5% pale cyan |", "|---|" + "---|" * (len(METRICS) + 3)]
for m, name in M.items():
    L.append(f"| {name} | " + " | ".join(f"{np.mean([S[m][k][x] for k in keys]):.4f}" for x in METRICS)
             + f" | {px[m][:, 0].mean():.2f} | {px[m][:, 1].mean():.2f} | {int((px[m][:, 0] > 0.5).sum())} |")
L += ["", "## Paired tests (two-sided Wilcoxon over the 141 images)", "",
      "| Comparison | " + " | ".join(METRICS) + " |", "|---|" + "---|" * len(METRICS)]
for a, b in [("cdef_paper", "cdef_authors_s141"), ("ext_icsp_max06_lcout", "cdef_authors_s141")]:
    cells = []
    for x in METRICS:
        u = np.array([S[a][k][x] for k in keys]); v = np.array([S[b][k][x] for k in keys])
        cells.append(f"{100 * (u.mean() / v.mean() - 1):+.1f}%, {100 * np.mean(u > v):.0f}% higher, p={wilcoxon(u - v).pvalue:.2g}")
    L.append(f"| {M[a]} vs {M[b]} | " + " | ".join(cells) + " |")
L += ["", "## Per dataset, vs the published CDEF (sample means; the published values are full-set means)", "",
      "| Set (n) | Version | " + " | ".join(METRICS) + " |", "|---|---|" + "---|" * len(METRICS)]
for d in DATASETS:
    sub = [k for k in keys if k[0] == d]
    L.append(f"| {d} ({len(sub)}) | published (full set) | " + " | ".join(f"{pub[x][d]:.4f}" for x in METRICS) + " |")
    for m in ("cdef_authors_s141", "cdef_paper"):
        L.append(f"| | {M[m]} | " + " | ".join(f"{np.mean([S[m][k][x] for k in sub]):.4f}" for x in METRICS) + " |")
L += ["", f"Pixel agreement, authors' code vs ours: mean |difference| {np.nanmean(diff):.2f} grey levels (median "
      f"{np.nanmedian(diff):.2f}, max {np.nanmax(diff):.2f}; 0-255).", ""]
worst = np.argsort(-np.nan_to_num(diff))[:5]
L.append("Largest differences: " + ", ".join(f"{keys[i][0]} {keys[i][1]} ({diff[i]:.1f})" for i in worst) + ".")
Path("docs/paper/results_authors_code.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
