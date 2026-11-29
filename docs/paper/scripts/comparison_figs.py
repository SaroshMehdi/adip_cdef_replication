"""Visual comparison sheets: rows = the figure images of one dataset (comparison/figure_images.csv),
columns = raw, the other methods' published code (outputs/cmp_*), your CDEF and the proposed method.
Writes figures/comparison_<dataset>.jpg."""
import csv
from pathlib import Path
import numpy as np, cv2

COLS = [(None, "Raw"), ("cmp_fusion", "Fusion"), ("cmp_bruie", "BRUIE"), ("cmp_untv", "UNTV"), ("cmp_tebcf", "TEBCF"),
        ("cmp_mlle", "MLLE"), ("cmp_mcla", "MCLA"), ("cmp_hfm", "HFM"), ("cmp_wwpf", "WWPF"), ("cmp_icsp", "ICSP"),
        ("cdef_paper", "CDEF"), ("ext_icsp_max06_lcout", "Proposed")]
H = 150


def tile(im, text):
    im = cv2.resize(im, (int(round(im.shape[1] * H / im.shape[0])), H), interpolation=cv2.INTER_AREA)
    bar = np.full((20, im.shape[1], 3), 255, np.uint8)
    cv2.putText(bar, text, (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
    return np.vstack([im, bar])


jobs = list(csv.reader(open("comparison/figure_images.csv")))
for d in dict.fromkeys(j[0] for j in jobs):
    rows = []
    for _, path in (j for j in jobs if j[0] == d):
        stem = Path(path).stem
        cells = []
        for m, name in COLS:
            p = Path(path) if m is None else next((Path("outputs") / m / d).rglob(stem + ".png"), None)
            im = cv2.imread(str(p)) if p else None
            if im is None:
                im = np.full((H, H, 3), 200, np.uint8); name += " (missing)"
            cells += [tile(im, name if m else f"{name} {stem}"), np.full((H + 20, 4, 3), 255, np.uint8)]
        rows.append(np.hstack(cells))
    w = max(r.shape[1] for r in rows)
    sheet = np.vstack([np.pad(r, ((0, 6), (0, w - r.shape[1]), (0, 0)), constant_values=255) for r in rows])
    cv2.imwrite(f"figures/comparison_{d}.jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(d, sheet.shape)
