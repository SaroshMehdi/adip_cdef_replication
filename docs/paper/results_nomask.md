# Eq. 2 mask on vs off (141-image sample)

Mask on = `config.yaml` (Eq. 2 as printed). Mask off = M = 1 everywhere, which is what the authors' released
code computes (`results_reproduction.md` Sec. 5). Means over the same 141 images.

## Your CDEF

| | UCIQE | FDUM | CEIQ | CCF | URanker | Pale cyan-white % | Blown % |
|---|---|---|---|---|---|---|---|
| Mask on (Eq. 2) | 0.6335 | 0.7352 | 3.5659 | 44.4928 | 2.4331 | 0.23 | 2.13 |
| Mask off (authors' code) | 0.6321 | 0.7315 | 3.5650 | 44.5295 | 2.4457 | 0.15 | 2.32 |
| Change (off vs on) | -0.2% (p=4.9e-13) | -0.5% (p=3.9e-05) | -0.0% (p=0.13) | +0.1% (p=0.5) | +0.5% (p=0.6) | -0.08 | +0.19 |

Images with any pale cyan-white pixels (> 0.5%): mask on 18, mask off 13.

Estimated full-set gap to the published CDEF (our full-set gap shifted by the sample's relative change):

| Set | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|
| UIEB (60 sample images) | -0.0% -> -0.2% | +2.7% -> +2.5% | +0.7% -> +0.7% | -3.4% -> -3.3% | -0.3% -> +0.5% |
| C60 (20 sample images) | -0.3% -> -0.5% | +2.5% -> +2.3% | +0.4% -> +0.3% | -2.4% -> -2.4% | +1.6% -> +2.2% |
| EUVP (31 sample images) | +0.8% -> +0.1% | +3.4% -> +1.8% | +0.0% -> -0.0% | +0.9% -> +1.0% | -0.8% -> -0.1% |
| UCCS (30 sample images) | +0.6% -> +0.5% | +9.2% -> +9.1% | +0.3% -> +0.3% | -0.9% -> -0.9% | +1.4% -> +1.2% |

## Proposed

| | UCIQE | FDUM | CEIQ | CCF | URanker | Pale cyan-white % | Blown % |
|---|---|---|---|---|---|---|---|
| Mask on (Eq. 2) | 0.6308 | 0.7477 | 3.5908 | 47.8151 | 2.7260 | 0.24 | 2.15 |
| Mask off (authors' code) | 0.6303 | 0.7464 | 3.5908 | 47.8471 | 2.7266 | 0.22 | 2.15 |
| Change (off vs on) | -0.1% (p=0.00071) | -0.2% (p=0.011) | +0.0% (p=0.22) | +0.1% (p=0.31) | +0.0% (p=0.27) | -0.01 | +0.00 |

Images with any pale cyan-white pixels (> 0.5%): mask on 18, mask off 18.
## Reading

**The mask hardly matters for the scores.**
- For your CDEF, switching it off changes every metric by 0.5% or less. URanker (+0.5%), CEIQ and CCF
  are not significant.
- The estimated full-set gaps to the published CDEF barely move. FDUM on UCCS goes from +9.2% to +9.1%.
  So the mask is **not** the cause of the reproduction gaps, and `config.yaml` can keep Eq. 2 as printed.
- For the proposed method nothing changes (URanker +0.0%, pale-cyan share the same). The brightest-channel
  illumination does not clip G and B, so the highlight mask has almost nothing to act on.

**Visually,** switching the mask off removes the pale cyan-white blotches from some images (18 images
with more than 0.5% pale cyan-white pixels become 13) and adds a few blown pixels (+0.19 points).

**For the paper:**
- Keep Eq. 2.
- Mention the code's mask bug in the reproduction section, as the reason the authors' outputs do not
  show these blotches.
- State that it changes the scores by under 0.5% (this table).
