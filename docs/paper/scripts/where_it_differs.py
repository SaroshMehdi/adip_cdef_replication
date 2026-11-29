"""Figure: raw | CDEF (authors' code) | CDEF (ours) | proposed, on the images in comparison/difference_images.csv
(chosen by eye from earlier figures as images where the extensions change the result visibly).
URanker is shown for our runs; the authors'-code outputs of these six images were not scored.
Writes figures/where_it_differs.jpg."""
import csv
from pathlib import Path
import numpy as np, cv2

DATASETS = ["UIEB", "C60", "EUVP", "UCCS"]
UR = {m: {(d, Path(r["image"]).stem): float(r["URanker"]) for d in DATASETS
          for r in csv.DictReader(open(f"results/scores/{m}_{d}.csv"))} for m in ["cdef_paper", "ext_icsp_max06_lcout"]}
COLS = [(None, "Raw"), ("cmp_cdef_authors", "CDEF (authors' code)"), ("cdef_paper", "CDEF (ours)"), ("ext_icsp_max06_lcout", "Proposed")]
H = 230
rows = []
for d, path in csv.reader(open("comparison/difference_images.csv")):
    s = Path(path).stem
    cells = []
    for m, name in COLS:
        im = cv2.imread(path if m is None else str(next((Path("outputs") / m / d).rglob(s + ".png"))))
        im = cv2.resize(im, (int(im.shape[1] * H / im.shape[0]), H), interpolation=cv2.INTER_AREA)
        t = name + (f"  URanker {UR[m][(d, s)]:.2f}" if m in UR else (f"  {d} {s}" if m is None else ""))
        bar = np.full((22, im.shape[1], 3), 255, np.uint8)
        cv2.putText(bar, t, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 0, 0), 1, cv2.LINE_AA)
        cells += [np.vstack([im, bar]), np.full((H + 22, 6, 3), 255, np.uint8)]
    rows.append(np.hstack(cells))
w = max(r.shape[1] for r in rows)
cv2.imwrite("figures/where_it_differs.jpg",
            np.vstack([np.pad(r, ((0, 6), (0, w - r.shape[1]), (0, 0)), constant_values=255) for r in rows]),
            [cv2.IMWRITE_JPEG_QUALITY, 92])
