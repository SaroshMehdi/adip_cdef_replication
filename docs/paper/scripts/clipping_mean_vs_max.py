"""How often ICSP's HSI-mean initial illumination clips the relit image, vs the brightest channel.
Illumination step alone (I * B^gamma / B-hat, gamma 0.6) on the 141-image sample and on UIEB 909_img_.
A pixel is clipped if any channel of the unclipped relit value exceeds 1. Small run: all cores."""
import os, sys
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import numpy as np
from cdef_paper import luminance_icsp as L
from cdef_paper.run_dataset import DATASETS, IMAGE_TYPES, read_image

STEP = {"UIEB": 15, "C60": 3, "EUVP": 17, "UCCS": 10}


def clipped(img, channel, gamma=0.6):
    img = np.clip(img.astype(np.float64), 0, 1)
    b0, b = L.illumination(img, alpha=67.0, sigma=10.0, eta=2.0, patch=15, channel=channel)
    out = img * (np.power(b, gamma) / b0)[..., None]
    return float((out > 1.0 + 1e-6).any(axis=2).mean()), float((out[..., 1] > 1.0 + 1e-6).mean())


def one(p):
    img = read_image(p)
    return clipped(img, "mean")[0], clipped(img, "max")[0]


if __name__ == "__main__":
    img = read_image(next(DATASETS["UIEB"].rglob("909_img_.*")))
    print("UIEB 909_img_: mean channel: any-channel clipped %.1f%%, green clipped %.1f%%; max channel: %.2f%%"
          % (100 * clipped(img, "mean")[0], 100 * clipped(img, "mean")[1], 100 * clipped(img, "max")[0]))
    paths = [p for d, k in STEP.items() for p in sorted(q for q in DATASETS[d].rglob("*") if q.suffix.lower() in IMAGE_TYPES)[::k]]
    with Pool(os.cpu_count()) as pool:
        r = np.array(pool.map(one, paths))
    for i, ch in enumerate(["mean (ICSP Eq. 7)", "max (brightest channel)"]):
        print(f"{ch}: images with >1% clipped pixels {int((r[:, i] > 0.01).sum())}/{len(r)}, >10% {int((r[:, i] > 0.10).sum())}, mean clipped share {100 * r[:, i].mean():.2f}%")
