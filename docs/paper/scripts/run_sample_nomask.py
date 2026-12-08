"""Sample run with Eq. 2's highlight mask off (M = 1), patched at import; the main code is unchanged.

Usage (from the project root): python docs/paper/scripts/run_sample_nomask.py <config> <method name> [workers]
"""
import os, sys
from functools import partial
from multiprocessing import Pool
from pathlib import Path
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
sys.path.insert(0, str(Path.cwd()))
import numpy as np
from cdef_paper import color_compensation
from cdef_paper.pipeline import load_config
from cdef_paper.run_dataset import DATASETS, IMAGE_TYPES, enhance_and_save

color_compensation.highlight_mask = lambda img, threshold=0.85: np.ones(img.shape[:2], np.float32)
STEP = {"UIEB": 15, "C60": 3, "EUVP": 17, "UCCS": 10}


if __name__ == "__main__":
    config, method = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else os.cpu_count()
    jobs = []
    for d, step in STEP.items():
        folder = Path("outputs") / method / d
        folder.mkdir(parents=True, exist_ok=True)
        for src in sorted(p for p in DATASETS[d].rglob("*") if p.suffix.lower() in IMAGE_TYPES)[::step]:
            if not (folder / (src.stem + ".png")).exists():
                jobs.append((src, folder / (src.stem + ".png")))
    print(method, len(jobs), "images", flush=True)
    with Pool(workers) as pool:
        list(pool.imap_unordered(partial(enhance_and_save, load_config(config)), jobs))
    print("done", method)
