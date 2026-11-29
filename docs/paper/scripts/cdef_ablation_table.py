"""CDEF's Table IV (UIEB, published) next to our runs of the same ablation rows, plus the LC fix.
Writes docs/paper/results_cdef_ablation.md."""
import csv
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon

METRICS = ["UCIQE", "FDUM", "CEIQ", "CCF", "URanker"]
PUB = {  # CDEF Table IV, as printed
    "Raw": [0.5196, 0.447, 3.0644, 20.5141, 0.3600],
    "-w/o LC": [0.6383, 0.7498, 3.5490, 40.2333, 2.2407],
    "-w/o TM": [0.6078, 0.6988, 3.3910, 37.3245, 1.9421],
    "-w/o CBM": [0.6486, 0.8112, 3.5408, 44.2872, 2.3153],
    "-w/o IDE": [0.6207, 0.7042, 3.5294, 34.3077, 1.9708],
    "-w/ MEF (in RGB)": [0.6228, 0.7178, 3.4403, 33.1875, 2.0132],
    "-w/ MEF (in Lab)": [0.6248, 0.7030, 3.5053, 37.4296, 2.1327],
    "Full model": [0.6468, 0.8307, 3.5544, 45.1072, 2.3990]}
OURS = {"Raw": "raw", "-w/o LC": "paper_abl_wo_lc", "-w/o TM": "paper_abl_wo_tm", "-w/o CBM": "paper_abl_wo_cbm",
        "-w/o IDE": "paper_abl_wo_ide", "-w/ MEF (in RGB)": "paper_abl_mef_rgb", "-w/ MEF (in Lab)": "paper_abl_mef_lab",
        "Full model": "cdef_paper", "LC fix in place of BIMEF (ours)": "ext_icsp_max06"}


def load(m):
    f = Path(f"results/scores/{m}_UIEB.csv")
    return {r["image"]: [float(r[k]) for k in METRICS] for r in csv.DictReader(open(f))} if f.exists() else None


S = {k: load(m) for k, m in OURS.items()}
L = ["# CDEF's ablation (Table IV, UIEB, 890 images): published vs our runs", "",
     "Each cell: published / ours (difference). Ours use the same switches (`cdef_paper/ablation/*.yaml`).", "",
     "| Row | " + " | ".join(METRICS) + " |", "|---|" + "---|" * len(METRICS)]
for row, m in OURS.items():
    s = S[row]
    if s is None:
        L.append(f"| {row} | " + " | ".join(["not scored"] * len(METRICS)) + " |"); continue
    ours = np.mean(list(s.values()), axis=0)
    if row in PUB:
        L.append(f"| {row} | " + " | ".join(f"{p:.4f} / {o:.4f} ({100 * (o / p - 1):+.1f}%)" for p, o in zip(PUB[row], ours)) + " |")
    else:
        L.append(f"| {row} | " + " | ".join(f"- / {o:.4f}" for o in ours) + " |")
a, b = S["LC fix in place of BIMEF (ours)"], S["-w/o LC"]
keys = sorted(a)
L += ["", "## LC fix vs no luminance compensation (ours, paired, UIEB)", "",
      "| Metric | Mean LC fix | Mean w/o LC | Images where LC fix is higher | Wilcoxon p |", "|---|---|---|---|---|"]
for i, k in enumerate(METRICS):
    x = np.array([a[j][i] for j in keys]); y = np.array([b[j][i] for j in keys])
    L.append(f"| {k} | {x.mean():.4f} | {y.mean():.4f} | {100 * np.mean(x > y):.0f}% | {wilcoxon(x - y).pvalue:.2g} |")
c = S["Full model"]
L += ["", "Same for BIMEF (your CDEF) vs w/o LC, URanker: "
      f"{np.mean([c[j][4] for j in keys]):.4f} vs {np.mean([b[j][4] for j in keys]):.4f}, "
      f"higher on {100 * np.mean([c[j][4] > b[j][4] for j in keys]):.0f}% of images.", ""]
Path("docs/paper/results_cdef_ablation.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
