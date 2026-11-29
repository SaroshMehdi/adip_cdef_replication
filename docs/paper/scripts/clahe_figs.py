"""CLAHE vs MLLE's local contrast step: full images and 4x crops of the flattest region of the raw image.

Columns: + LC fix (no local contrast), + LC fix + MLLE step (proposed), + LC fix + CLAHE. Writes
figures/clahe_vs_mlle.jpg. Images: a fixed random draw from the 371-image CLAHE sample.
"""
import csv, sys
sys.path.insert(0, ".")
from pathlib import Path
import numpy as np, cv2
from cdef_paper.run_dataset import DATASETS, IMAGE_TYPES

COLS = [("ext_icsp_max06", "+ LC fix", "ext_icsp_max06"), ("ext_icsp_max06_lcout", "+ MLLE step (proposed)", "ext_icsp_max06_lcout"),
        ("ext_icsp_clahe", "+ CLAHE", "ext_icsp_clahe_s371")]
keys = [(d, Path(r["image"]).stem) for d in DATASETS for r in csv.DictReader(open(f"results/scores/ext_icsp_clahe_s371_{d}.csv"))]
UR = {m: {(d, Path(r["image"]).stem): float(r["URanker"]) for d in DATASETS for r in csv.DictReader(open(f"results/scores/{sm}_{d}.csv"))}
      for m, _, sm in COLS}


def label(im, text):
    bar = np.full((24, im.shape[1], 3), 255, np.uint8)
    cv2.putText(bar, text, (4, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
    return np.vstack([im, bar])


def row(d, stem, h=240, c=64, zoom=4):
    raw = cv2.imread(str(next(p for p in DATASETS[d].rglob(stem + ".*") if p.suffix.lower() in IMAGE_TYPES)))
    g = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY).astype(np.float32)
    ls = cv2.blur(np.sqrt(np.maximum(cv2.blur(g * g, (7, 7)) - cv2.blur(g, (7, 7)) ** 2, 0)), (c, c))
    m = c // 2
    y, x = np.unravel_index(np.argmin(ls[m:-m, m:-m]), ls[m:-m, m:-m].shape)  # flattest c x c window
    cells = []
    for meth, name, _ in COLS:
        im = cv2.imread(str(next((Path("outputs") / meth / d).rglob(stem + ".*"))))
        im = cv2.resize(im, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_AREA) if im.shape[:2] != g.shape else im
        crop = cv2.resize(im[y:y + c, x:x + c], (c * zoom, c * zoom), interpolation=cv2.INTER_NEAREST)
        full = im.copy(); cv2.rectangle(full, (x, y), (x + c, y + c), (0, 0, 255), max(1, g.shape[0] // 150))
        full = cv2.resize(full, (int(full.shape[1] * h / full.shape[0]), h), interpolation=cv2.INTER_AREA)
        crop = cv2.resize(crop, (h, h), interpolation=cv2.INTER_NEAREST)
        cells += [label(full, f"{name}  UR {UR[meth][(d, stem)]:.2f}"), label(crop, f"{d} {stem} crop"),
                  np.full((h + 24, 8, 3), 255, np.uint8)]
    return np.hstack(cells)


if __name__ == "__main__":
    rng = np.random.default_rng(11)
    pick = [keys[i] for i in sorted(rng.choice(len(keys), 5, replace=False))]
    rows = [row(d, s) for d, s in pick]
    w = max(r.shape[1] for r in rows)
    out = np.vstack([np.pad(r, ((0, 8), (0, w - r.shape[1]), (0, 0)), constant_values=255) for r in rows])
    cv2.imwrite("figures/clahe_vs_mlle.jpg", out, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(pick)
