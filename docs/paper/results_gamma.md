# Where gamma 0.6 comes from (and how weak that is)

ICSP (Hou et al., TCSVT 2024) brightens the illumination with an L0 term. With the paper's
omega = -15, that term has no effect (see `cdef_paper/luminance_icsp.py`), so a gamma on the illumination
is used instead, as in LIME. ICSP gives no gamma.

The code comment says that on the two sample images in the authors' repository, gamma 0.5–0.6 "matched
the brightness of their output best". Rechecked on 2026-11-29. The table gives mean CIELAB L\* of the
LC step alone (the paper's settings, `icsp_luminance.yaml`) against the authors' full ICSP output:

| Image | Raw | ICSP output | Channel | g0.3 | g0.4 | g0.5 | g0.6 | g0.7 | g0.8 | g1.0 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gl_70 (640 x 480) | 23.1 | **42.0** | mean (ICSP Eq. 7) | 44.8 | 40.9 | 37.1 | 33.7 | 30.6 | 27.8 | 23.0 |
| | | | max (ours) | 35.6 | 33.3 | 31.2 | 29.3 | 27.6 | 25.9 | 22.9 |
| NF_420 (1280 x 720) | 18.2 | **27.0** | mean (ICSP Eq. 7) | 69.6 | 59.2 | 49.1 | 40.5 | 33.4 | 27.4 | 18.2 |
| | | | max (ours) | 51.8 | 44.7 | 38.6 | 33.2 | 28.6 | 24.6 | 18.2 |

The two images disagree:
- Gl_70 needs gamma ≈ 0.37 (mean channel) or below 0.3 (max channel).
- NF_420 needs gamma ≈ 0.8 (mean) or ≈ 0.72 (max).

Gamma 0.6 sits between them; it is not a match to either. The comparison is also loose, because ICSP's
output includes its reflectance, transmission and dehazing stages, while ours is only the illumination
step.

## What to write in the paper

- **Call gamma a free parameter of the adaptation, not a value taken from ICSP.** Gamma 0.6 lies inside
  the range implied by ICSP's own sample outputs (about 0.3 to 0.8).
- **Show it does not drive the result** (`results_sensitivity.md`): URanker changes by less than one
  point between gamma 0.2 and 0.8 (+11.5% to +12.3% against your CDEF). Gamma mainly sets brightness,
  and 0.6 keeps your CDEF's brightness (median L\* 54.2 vs 53.4).
- **Do not write that gamma was matched to ICSP's outputs.**

The comment in `cdef_paper/luminance_icsp.py` (lines 27–29) states the old claim. It should be reworded;
that is a main-code change, so ask first.
