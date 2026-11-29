"""Fusion-weight analysis on the 141-image sample (your CDEF, main code unchanged).

For each image: the share of the fusion weight each input gets (mean of its normalised weight map, as
used in Eq. 14), and the same with a fifth input F5 = MLLE local contrast of the base image (F1 if
greenish, else F2; settings of mlle_output.yaml). For the base and F5, the four factors of the weight
product (contrast, saturation, saliency, exposure; CDEF Eqs. 7-11) are averaged over the image, to show
which factor decides F5's weight. Also the mean |change| of the output when F5 is added.

Sample: UIEB every 15th, C60 every 3rd, EUVP every 17th, UCCS every 10th image (sorted), 141 images.
Writes docs/paper/fusion_weights.csv and docs/paper/results_fusion_weights.md.
"""
import csv, os, sys
from multiprocessing import Pool
from pathlib import Path
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
sys.path.insert(0, str(Path.cwd()))
import numpy as np, psutil
from cdef_paper import fusion as F
from cdef_paper.local_contrast import local_contrast
from cdef_paper.pipeline import enhance, load_config
from cdef_paper.run_dataset import DATASETS, IMAGE_TYPES, read_image

STEP = {"UIEB": 15, "C60": 3, "EUVP": 17, "UCCS": 10}
CFG = load_config()
LACE = {k: v for k, v in load_config("cdef_paper/extensions/mlle_output.yaml")["local_contrast"].items() if k != "at"}


def factors(img, fus):
    """Mean of each weight factor of an RGB input, on the scale the fusion uses."""
    space = fus.get("space", "yuv")
    x = F.FUSION_SPACES[space][0](img).astype(np.float64)
    unit, x = x, x * fus.get("value_range", 1.0)
    return dict(contrast=F.contrast_weight(x[..., 0]).mean(), saturation=F.saturation_weight(x[..., 1], x[..., 2]).mean(),
                saliency=F.saliency_weight(x, fus.get("saliency_blur")).mean(),
                exposure=F.exposure_weight(unit[..., 0], fus.get("phi", 0.5), fus.get("sigma", 0.2)).mean())


def one(job):
    d, src = job
    img = read_image(src)
    out, dbg = enhance(img, CFG)
    shares4 = [float(w.mean()) for w in dbg["weights"]]
    base = dbg["F1"] if dbg["tone"] == "greenish" else dbg["F2"]
    f5 = local_contrast(base, **LACE)
    fus = CFG.get("fusion", {})
    out5, w5 = F.multiscale_fusion([dbg["F1"], dbg["F2"], dbg["F3"], dbg["F4"], f5], **fus)
    shares5 = [float(w.mean()) for w in w5]
    fb, f5f, f3f, f4f = factors(base, fus), factors(f5, fus), factors(dbg["F3"], fus), factors(dbg["F4"], fus)
    row = dict(dataset=d, image=src.stem, tone=dbg["tone"], **{f"w4_F{i + 1}": s for i, s in enumerate(shares4)},
               **{f"w5_F{i + 1}": s for i, s in enumerate(shares5)}, out_change=float(np.abs(out5 - out).mean()))
    for name, fac in (("base", fb), ("f5", f5f), ("f3", f3f), ("f4", f4f)):
        row.update({f"{name}_{k}": v for k, v in fac.items()})
    return row


def init():
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)


if __name__ == "__main__":
    jobs = [(d, p) for d, k in STEP.items()
            for p in sorted(p for p in DATASETS[d].rglob("*") if p.suffix.lower() in IMAGE_TYPES)[::k]]
    with Pool(3, initializer=init) as pool:
        rows = pool.map(one, jobs, chunksize=4)
    with open("docs/paper/fusion_weights.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

    def stat(key, sub=rows):
        v = np.array([r[key] for r in sub]); return f"{100 * v.mean():.1f}% ({100 * np.percentile(v, 25):.0f}-{100 * np.percentile(v, 75):.0f})"

    L = ["# Fusion-weight analysis (141-image sample, your CDEF)", "",
         f"{len(rows)} images. Share of the fusion weight per input: mean of its normalised weight map (Eq. 11 and the",
         "brightness term), averaged over images; in brackets the interquartile range over images.", "",
         "| Inputs | F1 (statistic TM) | F2 (gray-world TM) | F3 (CBM) | F4 (IDE) | F5 (MLLE step on the base) |",
         "|---|---|---|---|---|---|",
         "| CDEF (4 inputs) | " + " | ".join(stat(f"w4_F{i}") for i in range(1, 5)) + " | - |",
         "| With F5 | " + " | ".join(stat(f"w5_F{i}") for i in range(1, 6)) + " |", ""]
    for tone in ("greenish", "bluish"):
        sub = [r for r in rows if r["tone"] == tone]
        if sub:
            L.append(f"- {tone} images ({len(sub)}): F5 share {stat('w5_F5', sub)}; base share without F5 "
                     f"{stat('w4_F1' if tone == 'greenish' else 'w4_F2', sub)}.")
    L += ["", "## Which factors decide the weights", "",
          "Ratio to the base image (F1 if greenish, else F2) of the image mean of each factor of the weight",
          "product (median over images, IQR in brackets):", "",
          "| Input / base | Contrast | Saturation | Saliency | Exposure |", "|---|---|---|---|---|"]
    for name, label in (("f3", "F3 (CBM)"), ("f4", "F4 (IDE)"), ("f5", "F5 (MLLE step)")):
        cells = []
        for k in ("contrast", "saturation", "saliency", "exposure"):
            r = np.array([x[f"{name}_{k}"] / x[f"base_{k}"] for x in rows])
            cells.append(f"{np.median(r):.2f} ({np.percentile(r, 25):.2f}-{np.percentile(r, 75):.2f})")
        L.append(f"| {label} | " + " | ".join(cells) + " |")
    oc = np.array([r["out_change"] for r in rows])
    L += ["", f"Output change when F5 is added: mean |difference| {oc.mean():.4f} on a 0-1 scale "
          f"(median {np.median(oc):.4f}, max {oc.max():.4f}).", ""]
    Path("docs/paper/results_fusion_weights.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
