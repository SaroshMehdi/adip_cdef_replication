"""Audit figures for the final method: rows = images, columns = raw, your CDEF, + LC fix, + local contrast (output), + both."""
import sys
sys.path.insert(0, ".")
from pathlib import Path
import numpy as np, cv2, pandas as pd
from cdef_paper.run_dataset import DATASETS, IMAGE_TYPES

S = Path("docs/paper")
COLS = [("raw", "Raw"), ("cdef_paper", "Your CDEF"), ("ext_icsp_max06", "+ LC fix"),
        ("ext_lc_output_std", "+ Local contrast"), ("ext_icsp_max06_lcout", "+ Both (proposed)")]
a = pd.read_csv(S / "audit_full.csv").set_index(["dataset", "image", "method"])
sc = {m: pd.concat([pd.read_csv(f"results/scores/{m}_{d}.csv").assign(dataset=d) for d in DATASETS]) for m, _ in COLS[1:]}
for m in sc:
    sc[m]["image"] = sc[m]["image"].map(lambda s: Path(s).stem)
    sc[m] = sc[m].set_index(["dataset", "image"])


def find(m, d, stem):
    if m == "raw":
        return next(p for p in DATASETS[d].rglob(stem + ".*") if p.suffix.lower() in IMAGE_TYPES)
    return next((Path("outputs") / m / d).rglob(stem + ".*"))


def tile(im, h, text):
    im = cv2.resize(im, (int(im.shape[1] * h / im.shape[0]), h), interpolation=cv2.INTER_AREA)
    bar = np.full((44, im.shape[1], 3), 255, np.uint8)
    for i, t in enumerate(text.split("\n")):
        cv2.putText(bar, t, (4, 17 + 20 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
    return np.vstack([im, bar])


def figure(items, out, h=220):
    rows = []
    for d, stem in items:
        cells = []
        for m, name in COLS:
            r = a.loc[(d, stem, m)]
            txt = f"{name}" + ("" if m == "raw" else f"  UR {sc[m].loc[(d, stem), 'URanker']:.2f}")
            txt += f"\n{d} {stem}  blown {100 * r.blown:.1f}%  cyan {100 * r.cyan:.1f}%"
            cells.append(tile(cv2.imread(str(find(m, d, stem))), h, txt))
            cells.append(np.full((h + 44, 6, 3), 255, np.uint8))
        rows.append(np.hstack(cells))
    w = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 8), (0, w - r.shape[1]), (0, 0)), constant_values=255) for r in rows]
    cv2.imwrite(str(out), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])


if __name__ == "__main__":
    figure([("EUVP", "test_p98_"), ("EUVP", "test_p494_"), ("EUVP", "test_p457_"), ("EUVP", "test_p158_")],
           "figures/final_audit_most_blown.jpg")
    figure([("EUVP", "test_p221_"), ("C60", "579"), ("UIEB", "323_img_"), ("UIEB", "479_img_")],
           "figures/final_audit_most_cyan.jpg")
    rng = np.random.default_rng(7)
    idx = sorted({(d, s) for d, s, _ in a.index})
    figure([idx[i] for i in rng.choice(len(idx), 5, replace=False)], "figures/final_audit_random.jpg")
    print("ok")
