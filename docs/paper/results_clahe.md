> **Not in the paper** (decision 2026-11-29). Kept for the review response if a reviewer asks for CLAHE.

# CLAHE ablation (371-image sample)

MLLE's locally adaptive contrast step vs CLAHE (Zuiderveld 1994; scikit-image / MATLAB adapthisteq
defaults: 8 x 8 tiles, clip limit 0.01, 256 bins), both on CIELAB L* of the fused output. Sample: every
5th image of UIEB, EUVP, UCCS and every 2nd of C60 (178 + 30 + 103 + 60 = 371). In brackets the change
vs your CDEF on these images. CLAHE outputs were made by applying the step to the saved outputs
(`post_local_contrast.py`; equal to the pipeline up to 8-bit rounding).

| Version | UCIQE | FDUM | CEIQ | CCF | URanker | URanker improved |
|---|---|---|---|---|---|---|
| Your CDEF | 0.6372 | 0.7601 | 3.5813 | 46.1739 | 2.5813 | - |
| + MLLE local contrast (output) | 0.6358 (-0.2%) | 0.7675 (+1.0%) | 3.6042 (+0.6%) | 49.2705 (+6.7%) | 2.7861 (+7.9%) | 98% |
| + CLAHE (output) | 0.6370 (-0.0%) | 0.8226 (+8.2%) | 3.6426 (+1.7%) | 52.5076 (+13.7%) | 2.9707 (+15.1%) | 95% |
| + LC fix | 0.6351 (-0.3%) | 0.7560 (-0.5%) | 3.5814 (+0.0%) | 46.1226 (-0.1%) | 2.6713 (+3.5%) | 75% |
| + LC fix + MLLE local contrast (proposed) | 0.6338 (-0.5%) | 0.7659 (+0.8%) | 3.6058 (+0.7%) | 49.5545 (+7.3%) | 2.8656 (+11.0%) | 96% |
| + LC fix + CLAHE (output) | 0.6350 (-0.3%) | 0.8188 (+7.7%) | 3.6452 (+1.8%) | 52.4423 (+13.6%) | 3.0362 (+17.6%) | 96% |

## Per dataset, URanker (mean)

| Version | UIEB | C60 | EUVP | UCCS |
|---|---|---|---|---|
| Your CDEF | 2.3054 | 2.0526 | 3.2227 | 2.5629 |
| + MLLE local contrast (output) | 2.5048 | 2.2998 | 3.4173 | 2.7799 |
| + CLAHE (output) | 2.7460 | 2.5741 | 3.4761 | 2.9681 |
| + LC fix | 2.3890 | 2.1645 | 3.3196 | 2.6496 |
| + LC fix + MLLE local contrast (proposed) | 2.5806 | 2.4044 | 3.5023 | 2.8488 |
| + LC fix + CLAHE (output) | 2.8069 | 2.6544 | 3.5548 | 3.0171 |

## Paired tests (pooled sample, two-sided Wilcoxon, Holm over the 5 metrics of each comparison)

| Comparison | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|
| + MLLE local contrast (output) vs + CLAHE (output) | -0.001, 46% * | -0.044, 8% ** | -0.029, 25% ** | -2.225, 40% ** | -0.171, 14% ** |
| + LC fix + MLLE local contrast (proposed) vs + LC fix + CLAHE (output) | -0.000, 47% * | -0.044, 10% ** | -0.030, 27% ** | -2.546, 39% ** | -0.164, 16% ** |
| + CLAHE (output) vs Your CDEF | -0.001, 39% ** | +0.061, 95% ** | +0.047, 85% ** | +5.826, 82% ** | +0.369, 95% ** |
| + LC fix + CLAHE (output) vs + LC fix | -0.001, 40% * | +0.058, 95% ** | +0.050, 87% ** | +6.172, 81% ** | +0.343, 94% ** |

Cells: median paired change, share of images where the first is higher, Holm-adjusted significance
(** p < 0.01, * p < 0.05).

## Artifacts (full sets for clipping, sample for noise)

Clipping, all 1,765 images (`audit_full.csv`):

| Version | Mean blown | Images with blown +5pp or more | Images with blown +2pp or more | Median ΔL\* |
|---|---|---|---|---|
| + LC fix + MLLE step (proposed) | 2.19% | 13 | 109 | +0.4 |
| + LC fix + CLAHE | 2.19% | 4 | 29 | −0.5 |
| + CLAHE alone | 2.24% | 0 | 0 | −1.1 |

Fine-scale energy in flat regions (371-image sample). The measure is the std of the Laplacian of the
grey output inside the smoothest quarter of the raw image (7 × 7 local std); "textured" is the rest.

| Version | Flat (median) | Textured (median) | Flat / textured |
|---|---|---|---|
| Your CDEF | 10.6 | 44.3 | 0.27 |
| + LC fix | 11.3 | 45.0 | 0.29 |
| + LC fix + MLLE step (proposed) | 13.2 | 48.3 | 0.29 |
| + LC fix + CLAHE | 24.3 | 56.1 | 0.47 |

- **CLAHE:** roughly doubles the fine-scale energy in flat regions. Against the MLLE step, the median
  ratio is 1.92, and it is higher on 99% of images.
- **MLLE step:** raises flat and textured regions in proportion, so the ratio stays at 0.29.
- **Visible in the crops** (`figures/clahe_vs_mlle.jpg`, `figures/clahe_vs_mlle_crop_uieb29.png`):
  - Smooth water in the source images carries JPEG 8 × 8 blocks.
  - CLAHE amplifies them into a visible mottled block pattern (UIEB 29_img_ water, C60 12577 dark
    background).
  - The MLLE step leaves them as faint as in the input, or smooths them (its Eq. 14 guided filter).

The measure alone cannot separate noise from faint real texture, but the crops show that in flat water it
is the compression blocks.

## Reading

**On the metrics, CLAHE beats MLLE's step.**
- It scores higher on every metric, with or without the LC fix. URanker rises +17.6% with CLAHE against
  +11.0% with the MLLE step, and CLAHE is higher on 84–86% of images.
- It also clips fewer highlights.

**The case for MLLE's step is therefore not the metrics.**
- CLAHE makes flat water and dark backgrounds blocky and noisy, a visible artifact that none of the five
  no-reference metrics penalises. They reward it: FDUM +8.2%, CCF +13.7%.
- This fits CDEF's own point (Fig. 8) and Li & Cavallaro (ICIP 2022) that these metrics reward artificial
  detail.

**Settings.** Both methods use their sources' settings: MLLE's paper for the MLLE step, and the
adapthisteq/scikit-image defaults for CLAHE. Neither was tuned.

**What a reviewer can still say.** A lower clip limit or larger tiles would amplify less noise (and less detail).
That would mean tuning CLAHE, and it is not done here.
