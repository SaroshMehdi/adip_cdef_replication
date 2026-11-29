"""Metric-free artifact audit on the full datasets for the 2x2 versions (plus the F1/F2 combination for comparison).

Per image and method: mean L*, 99th-percentile L*, blown (all channels >= 250), crushed (max channel <= 3),
vivid cyan (OpenCV hue 80-100, S > 0.6, V > 0.7), mean HSV saturation. Writes docs/paper/audit_full.csv. Run from the project root.
"""
import sys, csv
sys.path.insert(0, ".")
from pathlib import Path
from multiprocessing import Pool
import numpy as np, cv2, psutil
from cdef_paper.run_dataset import DATASETS, IMAGE_TYPES

METHODS = ["cdef_paper", "ext_icsp_max06", "ext_lc_output_std", "ext_icsp_max06_lcout", "ext_icsp_max06_mlle",
           "ext_clahe_output", "ext_icsp_clahe"]
OUT = Path("docs/paper/audit_full.csv")


def stats(im):
    L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) * 100 / 255
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    cyan = ((hsv[..., 0] >= 80) & (hsv[..., 0] <= 100) & (hsv[..., 1] > 153) & (hsv[..., 2] > 178)).mean()
    return dict(meanL=L.mean(), p99L=np.percentile(L, 99), blown=(im.min(2) >= 250).mean(),
                crush=(im.max(2) <= 3).mean(), cyan=cyan, sat=hsv[..., 1].mean() / 255)


def one(job):
    d, raw = job
    rows = []
    for m in ["raw"] + METHODS:
        p = raw if m == "raw" else next((Path("outputs") / m / d).rglob(raw.stem + ".*"), None)
        if p is None:
            continue
        rows.append(dict(dataset=d, image=raw.stem, method=m, **stats(cv2.imread(str(p), cv2.IMREAD_COLOR))))
    return rows


def init():
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    cv2.setNumThreads(1)


if __name__ == "__main__":
    jobs = [(d, p) for d in DATASETS for p in sorted(DATASETS[d].rglob("*")) if p.suffix.lower() in IMAGE_TYPES]
    with Pool(2, initializer=init) as pool, open(OUT, "w", newline="") as f:
        wr = None
        for rows in pool.imap_unordered(one, jobs, chunksize=8):
            for r in rows:
                if wr is None:
                    wr = csv.DictWriter(f, fieldnames=list(r)); wr.writeheader()
                wr.writerow(r)
    print("done", len(jobs))
