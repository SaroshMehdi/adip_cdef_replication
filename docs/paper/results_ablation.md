# Results: 2x2 ablation on the full datasets

Mean scores; in brackets the change vs your CDEF on the same images. No-reference metrics only.

## UIEB (890 images)

| Version | UCIQE | FDUM | CEIQ | CCF | URanker | URanker improved |
|---|---|---|---|---|---|---|
| CDEF (published) | 0.6468 | 0.8307 | 3.5544 | 45.1072 | 2.3990 | - |
| Your CDEF | 0.6466 | 0.8534 | 3.5801 | 43.5743 | 2.3916 | - |
| + LC fix (ICSP illumination) | 0.6464 (-0.0%) | 0.8523 (-0.1%) | 3.5871 (+0.2%) | 43.4336 (-0.3%) | 2.4644 (+3.0%) | 73% |
| + Local contrast (output) | 0.6451 (-0.2%) | 0.8491 (-0.5%) | 3.6035 (+0.7%) | 45.9691 (+5.5%) | 2.5939 (+8.5%) | 97% |
| + Both (proposed) | 0.6450 (-0.2%) | 0.8535 (+0.0%) | 3.6123 (+0.9%) | 46.3907 (+6.5%) | 2.6615 (+11.3%) | 95% |

## C60 (60 images)

| Version | UCIQE | FDUM | CEIQ | CCF | URanker | URanker improved |
|---|---|---|---|---|---|---|
| CDEF (published) | 0.6315 | 0.5832 | 3.4867 | 36.0389 | 1.8214 | - |
| Your CDEF | 0.6293 | 0.5975 | 3.4991 | 35.1890 | 1.8499 | - |
| + LC fix (ICSP illumination) | 0.6284 (-0.1%) | 0.6031 (+0.9%) | 3.5061 (+0.2%) | 35.5917 (+1.1%) | 1.9659 (+6.3%) | 78% |
| + Local contrast (output) | 0.6291 (-0.0%) | 0.5880 (-1.6%) | 3.5198 (+0.6%) | 36.1605 (+2.8%) | 2.1064 (+13.9%) | 100% |
| + Both (proposed) | 0.6284 (-0.1%) | 0.5963 (-0.2%) | 3.5297 (+0.9%) | 36.3747 (+3.4%) | 2.2268 (+20.4%) | 98% |

## EUVP (515 images)

| Version | UCIQE | FDUM | CEIQ | CCF | URanker | URanker improved |
|---|---|---|---|---|---|---|
| CDEF (published) | 0.6367 | 0.7062 | 3.6076 | 57.8109 | 3.3213 | - |
| Your CDEF | 0.6416 | 0.7299 | 3.6080 | 58.3126 | 3.2939 | - |
| + LC fix (ICSP illumination) | 0.6384 (-0.5%) | 0.7149 (-2.1%) | 3.5957 (-0.3%) | 57.9006 (-0.7%) | 3.3772 (+2.5%) | 71% |
| + Local contrast (output) | 0.6394 (-0.4%) | 0.7414 (+1.6%) | 3.6271 (+0.5%) | 61.6255 (+5.7%) | 3.4589 (+5.0%) | 90% |
| + Both (proposed) | 0.6360 (-0.9%) | 0.7284 (-0.2%) | 3.6133 (+0.1%) | 61.6040 (+5.6%) | 3.5302 (+7.2%) | 87% |

## UCCS (300 images)

| Version | UCIQE | FDUM | CEIQ | CCF | URanker | URanker improved |
|---|---|---|---|---|---|---|
| CDEF (published) | 0.6077 | 0.5925 | 3.6328 | 43.7368 | 2.5748 | - |
| Your CDEF | 0.6112 | 0.6471 | 3.6424 | 43.3472 | 2.6113 | - |
| + LC fix (ICSP illumination) | 0.6049 (-1.0%) | 0.6320 (-2.3%) | 3.6350 (-0.2%) | 42.7141 (-1.5%) | 2.6996 (+3.4%) | 82% |
| + Local contrast (output) | 0.6105 (-0.1%) | 0.6995 (+8.1%) | 3.6646 (+0.6%) | 50.6529 (+16.9%) | 2.8369 (+8.6%) | 100% |
| + Both (proposed) | 0.6046 (-1.1%) | 0.6829 (+5.5%) | 3.6592 (+0.5%) | 50.2158 (+15.8%) | 2.9046 (+11.2%) | 100% |

# Significance (paired Wilcoxon signed-rank, two-sided, Holm-corrected per comparison)

| Comparison | Dataset | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|---|
| + LC fix (ICSP illumination) vs Your CDEF | UIEB | -0.000, 49% n.s. | -0.003, 47% n.s. | +0.006, 61% ** | -0.441, 42% ** | +0.065, 73% ** |
| + LC fix (ICSP illumination) vs Your CDEF | C60 | -0.000, 48% n.s. | +0.009, 53% n.s. | +0.003, 57% n.s. | -0.551, 45% n.s. | +0.105, 78% ** |
| + LC fix (ICSP illumination) vs Your CDEF | EUVP | -0.004, 31% ** | -0.016, 31% ** | -0.008, 36% ** | -0.456, 40% ** | +0.075, 71% ** |
| + LC fix (ICSP illumination) vs Your CDEF | UCCS | -0.007, 20% ** | -0.029, 25% ** | -0.004, 35% ** | -0.941, 33% ** | +0.090, 82% ** |
| + Local contrast (output) vs Your CDEF | UIEB | -0.001, 32% ** | +0.003, 52% n.s. | +0.022, 81% ** | +2.414, 70% ** | +0.189, 97% ** |
| + Local contrast (output) vs Your CDEF | C60 | +0.001, 53% n.s. | -0.003, 47% n.s. | +0.020, 82% ** | +1.552, 60% n.s. | +0.249, 100% ** |
| + Local contrast (output) vs Your CDEF | EUVP | -0.002, 14% ** | +0.016, 69% ** | +0.019, 70% ** | +3.576, 76% ** | +0.143, 90% ** |
| + Local contrast (output) vs Your CDEF | UCCS | -0.002, 23% ** | +0.055, 94% ** | +0.023, 79% ** | +7.237, 99% ** | +0.209, 100% ** |
| + Both (proposed) vs Your CDEF | UIEB | -0.002, 43% ** | +0.002, 52% n.s. | +0.031, 81% ** | +2.751, 71% ** | +0.261, 95% ** |
| + Both (proposed) vs Your CDEF | C60 | +0.001, 53% n.s. | -0.000, 50% n.s. | +0.026, 75% ** | +1.737, 62% n.s. | +0.335, 98% ** |
| + Both (proposed) vs Your CDEF | EUVP | -0.006, 22% ** | -0.001, 49% n.s. | +0.008, 55% ** | +3.691, 76% ** | +0.208, 87% ** |
| + Both (proposed) vs Your CDEF | UCCS | -0.008, 20% ** | +0.029, 74% ** | +0.017, 67% ** | +6.998, 98% ** | +0.277, 100% ** |
| + Both (proposed) vs + LC fix (ICSP illumination) | UIEB | -0.001, 31% ** | +0.007, 57% * | +0.023, 82% ** | +3.064, 74% ** | +0.183, 97% ** |
| + Both (proposed) vs + LC fix (ICSP illumination) | C60 | -0.000, 45% n.s. | -0.002, 48% n.s. | +0.022, 80% ** | +0.525, 55% n.s. | +0.246, 100% ** |
| + Both (proposed) vs + LC fix (ICSP illumination) | EUVP | -0.002, 13% ** | +0.017, 70% ** | +0.018, 69% ** | +3.997, 76% ** | +0.131, 89% ** |
| + Both (proposed) vs + LC fix (ICSP illumination) | UCCS | -0.001, 25% ** | +0.052, 95% ** | +0.024, 75% ** | +7.574, 99% ** | +0.187, 100% ** |
| + Both (proposed) vs + Local contrast (output) | UIEB | -0.000, 50% n.s. | +0.005, 55% * | +0.007, 66% ** | +0.227, 54% * | +0.060, 71% ** |
| + Both (proposed) vs + Local contrast (output) | C60 | -0.001, 48% n.s. | +0.007, 62% n.s. | +0.004, 58% n.s. | -0.122, 47% n.s. | +0.090, 77% ** |
| + Both (proposed) vs + Local contrast (output) | EUVP | -0.004, 29% ** | -0.014, 33% ** | -0.007, 36% ** | -0.042, 49% n.s. | +0.058, 69% ** |
| + Both (proposed) vs + Local contrast (output) | UCCS | -0.007, 20% ** | -0.029, 23% ** | -0.005, 29% ** | -0.743, 32% ** | +0.065, 80% ** |

Cells: median paired change, share of images improved, Holm-adjusted significance (** p < 0.01, * p < 0.05).
