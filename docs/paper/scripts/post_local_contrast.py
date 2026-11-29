"""Apply an output-position local contrast config to saved outputs, without rerunning the pipeline.

With `local_contrast.at: output` the step is the last one, so applying it to the saved output of the
config without it gives the same image up to 8-bit rounding. Checked against the pipeline with MLLE's step:
ext_icsp_max06 + local contrast vs ext_icsp_max06_lcout, 12 random images, max difference 4/255 and fewer
than 0.02% of pixels differing by more than 1/255.

usage (from the project root): python docs/paper/scripts/post_local_contrast.py <config> <source method> <new method>
e.g. cdef_paper/extensions/icsp_clahe.yaml ext_icsp_max06 ext_icsp_clahe
"""
import os, sys
from functools import partial
from multiprocessing import Pool
from pathlib import Path
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
sys.path.insert(0, str(Path.cwd()))
import psutil
from cdef_paper.local_contrast import local_contrast
from cdef_paper.pipeline import load_config
from cdef_paper.run_dataset import read_image, write_image


def one(settings, job):
    src, dst = job
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(".tmp.png")
    write_image(tmp, local_contrast(read_image(src), **settings))
    os.replace(tmp, dst)


def init():
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)


if __name__ == "__main__":
    config, source, method = sys.argv[1:4]
    settings = dict(load_config(config)["local_contrast"])
    assert settings.pop("at") == "output", "only the output position can be applied afterwards"
    root = Path("outputs") / source
    jobs = [(p, Path("outputs") / method / p.relative_to(root)) for p in sorted(root.rglob("*.png"))
            if not p.name.endswith(".tmp.png")]
    jobs = [j for j in jobs if not j[1].exists()]
    print(method, len(jobs), "images", flush=True)
    with Pool(3, initializer=init) as pool:
        for _ in pool.imap_unordered(partial(one, settings), jobs, chunksize=8):
            pass
    print("done", method)
