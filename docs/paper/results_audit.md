# Artifact audit on the full datasets (1,765 images)

These statistics use no metric and are computed on every output image (`scripts/audit_full.py`, per-image values in
`audit_full.csv`). The definitions:

- **Blown:** all three channels ≥ 250.
- **Crushed:** brightest channel ≤ 3.
- **Vivid cyan:** OpenCV hue 80–100 (160–200°), S > 0.6, V > 0.7. This is a screen for water that has turned
  cyan, not a quality measure.
- **ΔL\*:** the per-image change in mean CIELAB L\* against your CDEF.

The F1/F2 combination (the earlier setting) is shown for comparison.

## All four sets

| Version | Median L\* | Blown (mean) | Crushed | Vivid cyan | ΔL\* median | Blown +2pp or more | Blown +5pp or more | Cyan +10pp or more |
|---|---|---|---|---|---|---|---|---|
| Raw | 49.1 | 0.02% | 0.12% | 7.38% | | | | |
| Your CDEF | 53.0 | 2.28% | 1.33% | 0.28% | | | | |
| + LC fix | 53.6 | 2.24% | 1.46% | 0.51% | +0.5 | 26 | 3 | 21 |
| + Local contrast (output) | 52.8 | 2.17% | 1.14% | 0.27% | −0.1 | 55 | 2 | 0 |
| **+ Both (proposed)** | 53.5 | **2.19%** | 1.21% | 0.50% | +0.4 | **109** | **13** | **20** |
| LC fix + local contrast on F1/F2 (earlier) | 53.6 | 3.78% | 2.04% | 0.45% | +0.5 | 564 | 59 | 20 |

"+2pp or more" counts the images whose blown share rose by at least 2 points against your CDEF; the other
count columns work the same way.

**Per set, for the proposed method:**

| Set | Blown +5pp or more | Blown +2pp or more | Cyan +10pp or more |
|---|---|---|---|
| UIEB | 0 | 16 | 12 |
| C60 | 0 | 0 | 1 |
| EUVP | 13 | 67 | 7 |
| UCCS | 0 | 26 | 0 |

## What this shows

1. **Moving local contrast to the output fixed the clipping problem of the F1/F2 setting.**
   - Mean blown share: 2.19% (proposed), against 2.28% for your CDEF and 3.78% for the F1/F2 setting.
   - Images with 5 or more points more blown: 13 (proposed), against 59 for the F1/F2 setting.
   - Images with 2 or more points more blown: 109 (proposed), against 564 for the F1/F2 setting.
2. **The remaining blown highlights come mostly from the LC fix on bright EUVP sand, and local contrast
   compounds them.** All 13 images with 5 or more points more blown are EUVP.
   - EUVP test_p98_: blown 3.9% (CDEF) → 8.8% (LC fix) → 17.6% (both).
   - EUVP test_p494_: blown 1.1% → 8.7% → 11.2%.

   In these images, the sand turns white (`figures/final_audit_most_blown.jpg`). EUVP's test images are small
   (about 256 px) and have bright sandy bottoms.
3. **Cyan water comes from the LC fix alone.** Local contrast adds none (0 images).
   - About 20 images turn vivid cyan: 12 in UIEB, 7 in EUVP, 1 in C60.
   - Examples: C60 579, UIEB 323_img_, UIEB 479_img_ (`figures/final_audit_most_cyan.jpg`).
4. **URanker does not always penalise the cyan shift.**
   - C60 579: URanker rises from 0.50 to 1.70, while the water turns saturated cyan.
   - UIEB 323_img_ (1.77 → 1.70) and UIEB 479_img_ (1.71 → 1.33): URanker falls.

   Report this next to Li & Cavallaro (ICIP 2022) as evidence that the no-reference metrics, URanker
   included, can reward a colour shift.
5. **(Update: these come from Eq. 2's highlight mask on top of BIMEF clipping; the authors' code has a bug that disables the mask, so its outputs do not show them. See `results_reproduction.md` Sec. 5.)** Your CDEF's own posterised cyan/pink blotches stay or change shape (UIEB 479_img_). In bright sand
   (EUVP test_p98_, test_p494_, test_p158_), the LC fix removes CDEF's cyan blotches but whitens the sand
   instead. Both are artifacts of the tone mapping and fusion, not of the local contrast step.
6. **Brightness:** the median change is +0.4 L\*. The largest single change is +7.9 (EUVP test_p35_), and the
   largest darkening is −4.2 (UIEB 737_img_). The method does not raise the metrics by brightening the
   whole set.

## Visual check (random images)

`figures/final_audit_random.jpg` shows five random images: UIEB 290_img_, 4, 834_img_, 211_img_ and
760_img_.
- The proposed outputs differ from your CDEF mainly in local contrast on texture (rocks, coral, turtle shell).
- No new artifacts are visible at this size.
- On UIEB 834_img_, the water behind the shark is less yellow-green than in your CDEF.

## Limitations to state in the paper

- The LC fix turns water vivid cyan in about 1% of images (20/1,765).
- It whitens bright sand in EUVP (13 images with 5 or more points more blown, after local contrast).
- The local contrast step amplifies whatever the earlier stages leave, including CDEF's own blotches.
- No parameter was changed after this audit.
