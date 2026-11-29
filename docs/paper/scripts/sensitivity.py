"""Sensitivity of the proposed method to gamma (LC fix), beta and the window (local contrast), on the 141-image sample.

One parameter is varied at a time; the others stay at the proposed values (gamma 0.6, beta 2, window 25). The
proposed values come from the authors' outputs (gamma) and MLLE (beta, window), so this is a robustness check
and no value is picked from it. Every score is the mean over the same 141 images; "blown" is the share of
pixels with all channels >= 250. Writes docs/paper/results_sensitivity.md and figures/sensitivity.png.
"""
import csv
from pathlib import Path
import numpy as np, cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

METRICS = ["UCIQE", "FDUM", "CEIQ", "CCF", "URanker"]
DATASETS = ["UIEB", "C60", "EUVP", "UCCS"]
SWEEPS = {r"$\gamma$ (illumination step)": ("gamma", [0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0], 0.6),
          r"$\beta$ (local contrast)": ("beta", [1.5, 2.0, 2.5, 3.0], 2.0),
          "window (local contrast)": ("block", [15, 25, 35, 51], 25)}


def name(p, v):
    return "ext_icsp_max06_lcout" if v == SWEEPS[next(k for k in SWEEPS if SWEEPS[k][0] == p)][2] else \
        f"sens_{p}_{int(round(v * 10)):02d}" if p != "block" else f"sens_block_{v}"


def scores(m):
    return {(d, Path(r["image"]).stem): {k: float(r[k]) for k in METRICS}
            for d in DATASETS for r in csv.DictReader(open(f"results/scores/{m}_{d}.csv"))}


sample = set(scores("sens_beta_15"))
assert len(sample) == 141, len(sample)


def summary(m):
    s = scores(m)
    out = {k: np.mean([s[i][k] for i in sorted(sample)]) for k in METRICS}
    blown = []
    for d, stem in sorted(sample):
        im = cv2.imread(str(next((Path("outputs") / m / d).rglob(stem + ".*"))))
        blown.append((im.min(2) >= 250).mean())
    out["Blown %"] = 100 * np.mean(blown)
    return out


base = summary("cdef_paper")
res = {(p, v): summary(name(p, v)) for _, (p, vals, _) in SWEEPS.items() for v in vals}
cols = METRICS + ["Blown %"]
lines = ["# Sensitivity on the 141-image sample", "",
         "One parameter varied at a time; the others at the proposed values (gamma 0.6, beta 2, window 25).",
         "Means over the same 141 images (UIEB every 15th, C60 every 3rd, EUVP every 17th, UCCS every 10th);",
         "in brackets the change vs your CDEF on these images. The proposed value is marked with *. No value was",
         "chosen from this table.", "",
         "| Setting | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols),
         "| Your CDEF | " + " | ".join(f"{base[k]:.4f}" if k != "Blown %" else f"{base[k]:.2f}" for k in cols) + " |"]
for label, (p, vals, default) in SWEEPS.items():
    for v in vals:
        r = res[(p, v)]
        cells = [f"{r[k]:.4f} ({100 * (r[k] / base[k] - 1):+.1f}%)" if k != "Blown %" else f"{r[k]:.2f}" for k in cols]
        lines.append(f"| {p} = {v}{'*' if v == default else ''} | " + " | ".join(cells) + " |")
out = Path("docs/paper/results_sensitivity.md")
notes = out.read_text(encoding="utf-8") if out.exists() else ""
notes = notes[notes.index("Figure: "):] if "Figure: " in notes else ""  # hand-written notes are kept
out.write_text("\n".join(lines) + "\n" + ("\n" + notes if notes else ""), encoding="utf-8")
print("\n".join(lines))

fig, axes = plt.subplots(2, 3, figsize=(12, 6.5), sharex="col")
for j, (label, (p, vals, default)) in enumerate(SWEEPS.items()):
    for row, (keys, ylabel) in enumerate([(METRICS, "% change vs CDEF (ours)"), (["Blown %"], "blown pixels (%)")]):
        ax = axes[row, j]
        for k in keys:
            y = [res[(p, v)][k] if k == "Blown %" else 100 * (res[(p, v)][k] / base[k] - 1) for v in vals]
            ax.plot(vals, y, marker="o", lw=1.5, ms=4, label=k)
        if row == 1:
            ax.axhline(base["Blown %"], color="0.5", ls="--", lw=1, label="CDEF (ours)")
            ax.set_xlabel(label)
        else:
            ax.axhline(0, color="0.5", lw=0.8)
        ax.axvline(default, color="0.7", ls=":", lw=1)
        ax.set_ylabel(ylabel)
        ax.spines[["top", "right"]].set_visible(False)
axes[0, 0].legend(frameon=False, fontsize=8)
axes[1, 0].legend(frameon=False, fontsize=8)
fig.suptitle("Sensitivity on the 141-image sample (dotted line: proposed value)", fontsize=11)
fig.tight_layout()
fig.savefig("figures/sensitivity.png", dpi=150)
