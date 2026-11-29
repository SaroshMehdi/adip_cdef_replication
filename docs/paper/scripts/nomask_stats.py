"""Eq. 2 mask on (config.yaml, as printed) vs off (as the authors' code computes), on the 141-image sample.

For your CDEF and the proposed method: mean scores on the sample with the mask on (full-set scores restricted
to the sample) and off, the change, paired Wilcoxon tests, and an estimate of where the full-set gap to the
published CDEF would move (full-set gap + the relative change on the sample, a rough approximation). Also the
pale cyan-white share (G, B > 0.97, R < 0.85) and blown pixels. Writes docs/paper/results_nomask.md.
"""
import csv
from pathlib import Path
import numpy as np, cv2
from scipy.stats import wilcoxon

METRICS = ["UCIQE", "FDUM", "CEIQ", "CCF", "URanker"]
DATASETS = ["UIEB", "C60", "EUVP", "UCCS"]
PAIRS = [("Your CDEF", "cdef_paper", "sample_cdef_nomask"), ("Proposed", "ext_icsp_max06_lcout", "sample_prop_nomask")]


def scores(m):
    return {(d, Path(r["image"]).stem): {k: float(r[k]) for k in METRICS}
            for d in DATASETS for r in csv.DictReader(open(f"results/scores/{m}_{d}.csv"))}


pub = {}
for r in csv.reader(l for l in open("docs/paper/cdef_published_tables.csv") if not l.startswith("#")):
    if r[0] == "CDEF (paper)":
        pub[r[2]] = dict(zip(["EUVP", "UIEB", "C60", "UCCS"], map(float, r[3:])))


def pale(m, d, s):
    im = cv2.cvtColor(cv2.imread(str(next((Path("outputs") / m / d).rglob(s + ".png")))), cv2.COLOR_BGR2RGB) / 255.0
    return 100 * ((im[..., 1] > 0.97) & (im[..., 2] > 0.97) & (im[..., 0] < 0.85)).mean(), 100 * (im.min(2) >= 250 / 255).mean()


L = ["# Eq. 2 mask on vs off (141-image sample)", "",
     "Mask on = `config.yaml` (Eq. 2 as printed). Mask off = M = 1 everywhere, which is what the authors' released",
     "code computes (`results_reproduction.md` Sec. 5). Means over the same 141 images.", ""]
for name, on, off in PAIRS:
    A, B = scores(on), scores(off)
    keys = sorted(B)
    assert len(keys) == 141 and all(k in A for k in keys)
    L += [f"## {name}", "", "| | " + " | ".join(METRICS) + " | Pale cyan-white % | Blown % |", "|---|" + "---|" * (len(METRICS) + 2)]
    pc = {m: np.array([pale(m, d, s) for d, s in keys]) for m in (on, off)}
    for lab, S, m in (("Mask on (Eq. 2)", A, on), ("Mask off (authors' code)", B, off)):
        L.append(f"| {lab} | " + " | ".join(f"{np.mean([S[k][x] for k in keys]):.4f}" for x in METRICS)
                 + f" | {pc[m][:, 0].mean():.2f} | {pc[m][:, 1].mean():.2f} |")
    cells = []
    for x in METRICS:
        a = np.array([A[k][x] for k in keys]); b = np.array([B[k][x] for k in keys])
        cells.append(f"{100 * (b.mean() / a.mean() - 1):+.1f}% (p={wilcoxon(b - a).pvalue:.2g})" if np.any(b - a) else "0")
    L.append("| Change (off vs on) | " + " | ".join(cells) + f" | {pc[off][:, 0].mean() - pc[on][:, 0].mean():+.2f} | {pc[off][:, 1].mean() - pc[on][:, 1].mean():+.2f} |")
    L.append(f"\nImages with any pale cyan-white pixels (> 0.5%): mask on {int((pc[on][:, 0] > 0.5).sum())}, mask off {int((pc[off][:, 0] > 0.5).sum())}.\n")
    if name == "Your CDEF":
        L += ["Estimated full-set gap to the published CDEF (our full-set gap shifted by the sample's relative change):", "",
              "| Set | " + " | ".join(METRICS) + " |", "|---|" + "---|" * len(METRICS)]
        for d in DATASETS:
            full = {x: np.mean([float(r[x]) for r in csv.DictReader(open(f"results/scores/cdef_paper_{d}.csv"))]) for x in METRICS}
            row = []
            for x in METRICS:
                sub = [k for k in keys if k[0] == d]
                rel = np.mean([B[k][x] for k in sub]) / np.mean([A[k][x] for k in sub])
                row.append(f"{100 * (full[x] / pub[x][d] - 1):+.1f}% -> {100 * (full[x] * rel / pub[x][d] - 1):+.1f}%")
            L.append(f"| {d} ({len([k for k in keys if k[0] == d])} sample images) | " + " | ".join(row) + " |")
        L.append("")
Path("docs/paper/results_nomask.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
