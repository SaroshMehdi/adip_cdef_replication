# Runtime (2026-11-29)

**Setup:** AMD Ryzen 5 5600X, Python 3.14.7, NumPy 2.5.3, OpenCV 5.0.0. Single process, one thread
(OMP/BLAS/OpenCV limited to 1), no other load. Images are evenly spaced through each set (UIEB 12,
C60 6, EUVP 12, UCCS 12). Times are medians per image, with seconds per megapixel in brackets.

| Set (median size) | Your CDEF | Proposed | ICSP illumination step alone | MLLE step alone |
|---|---|---|---|---|
| UIEB (0.53 MP) | 2.84 s (5.4 s/MP) | 3.12 s (5.8 s/MP) | 0.95 s | 0.21 s |
| C60 (0.92 MP) | 4.87 s (5.3 s/MP) | 5.15 s (5.6 s/MP) | 1.30 s | 0.36 s |
| EUVP (0.07 MP) | 0.29 s (4.4 s/MP) | 0.26 s (4.0 s/MP) | 0.05 s | 0.02 s |
| UCCS (0.12 MP) | 0.53 s (4.4 s/MP) | 0.49 s (4.0 s/MP) | 0.08 s | 0.04 s |

**What this shows:**
- **The ICSP step replaces BIMEF; it is not added to it.** The proposed method costs 5–10% more time
  than your CDEF on the larger UIEB and C60 images, and is slightly faster on the small EUVP and UCCS
  images.
- **MLLE's step costs about 0.35–0.4 s/MP.**
- **The ICSP step is the larger cost** (its conjugate-gradient solve), and grows faster than linearly
  with image size: 0.7 s/MP on small images, 1.4–1.7 s/MP on large ones.

CDEF's Table III reports runtimes on different hardware and software, so its numbers are not comparable
to these. If the paper compares runtimes, time all methods on one machine.
