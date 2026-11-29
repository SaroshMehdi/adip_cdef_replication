# Sensitivity on the 141-image sample

One parameter varied at a time; the others at the proposed values (gamma 0.6, beta 2, window 25).
Means over the same 141 images (UIEB every 15th, C60 every 3rd, EUVP every 17th, UCCS every 10th);
in brackets the change vs your CDEF on these images. The proposed value is marked with *. No value was
chosen from this table.

| Setting | UCIQE | FDUM | CEIQ | CCF | URanker | Blown % |
|---|---|---|---|---|---|---|
| Your CDEF | 0.6335 | 0.7352 | 3.5659 | 44.4928 | 2.4331 | 2.13 |
| gamma = 0.2 | 0.6431 (+1.5%) | 0.8252 (+12.2%) | 3.5941 (+0.8%) | 50.6637 (+13.9%) | 2.7254 (+12.0%) | 1.57 |
| gamma = 0.4 | 0.6372 (+0.6%) | 0.7854 (+6.8%) | 3.5936 (+0.8%) | 49.1790 (+10.5%) | 2.7311 (+12.3%) | 1.88 |
| gamma = 0.5 | 0.6340 (+0.1%) | 0.7667 (+4.3%) | 3.5921 (+0.7%) | 48.4905 (+9.0%) | 2.7272 (+12.1%) | 2.02 |
| gamma = 0.6* | 0.6308 (-0.4%) | 0.7477 (+1.7%) | 3.5908 (+0.7%) | 47.8151 (+7.5%) | 2.7260 (+12.0%) | 2.15 |
| gamma = 0.7 | 0.6277 (-0.9%) | 0.7299 (-0.7%) | 3.5888 (+0.6%) | 47.2294 (+6.2%) | 2.7209 (+11.8%) | 2.25 |
| gamma = 0.8 | 0.6247 (-1.4%) | 0.7132 (-3.0%) | 3.5865 (+0.6%) | 46.6943 (+4.9%) | 2.7123 (+11.5%) | 2.34 |
| gamma = 1.0 | 0.6193 (-2.2%) | 0.6845 (-6.9%) | 3.5797 (+0.4%) | 45.7109 (+2.7%) | 2.6879 (+10.5%) | 2.49 |
| beta = 1.5 | 0.6303 (-0.5%) | 0.7388 (+0.5%) | 3.5837 (+0.5%) | 45.5798 (+2.4%) | 2.6544 (+9.1%) | 1.95 |
| beta = 2.0* | 0.6308 (-0.4%) | 0.7477 (+1.7%) | 3.5908 (+0.7%) | 47.8151 (+7.5%) | 2.7260 (+12.0%) | 2.15 |
| beta = 2.5 | 0.6310 (-0.4%) | 0.7517 (+2.2%) | 3.5955 (+0.8%) | 49.0927 (+10.3%) | 2.7664 (+13.7%) | 2.27 |
| beta = 3.0 | 0.6310 (-0.4%) | 0.7540 (+2.6%) | 3.5981 (+0.9%) | 49.9963 (+12.4%) | 2.7932 (+14.8%) | 2.34 |
| block = 15 | 0.6322 (-0.2%) | 0.7691 (+4.6%) | 3.5828 (+0.5%) | 48.0569 (+8.0%) | 2.6541 (+9.1%) | 2.36 |
| block = 25* | 0.6308 (-0.4%) | 0.7477 (+1.7%) | 3.5908 (+0.7%) | 47.8151 (+7.5%) | 2.7260 (+12.0%) | 2.15 |
| block = 35 | 0.6294 (-0.7%) | 0.7348 (-0.1%) | 3.5975 (+0.9%) | 47.5829 (+6.9%) | 2.7496 (+13.0%) | 1.99 |
| block = 51 | 0.6274 (-1.0%) | 0.7239 (-1.5%) | 3.6003 (+1.0%) | 47.2842 (+6.3%) | 2.7284 (+12.1%) | 1.81 |

Figure: `figures/sensitivity.png`.

## Reading

**URanker is flat in gamma.** Between gamma 0.2 and 0.8 it stays at +11.5% to +12.3%.
- At gamma 1.0 the illumination gain B^(gamma-1) is 1, so the luminance step does nothing. Even then,
  URanker is still +10.5%: most of the URanker gain comes from the local contrast and from leaving out
  BIMEF, not from how much the image is brightened.
- Gamma mainly trades the detail and colour metrics against brightness:

  | gamma | Median L\* | FDUM | CCF | Blown |
  |---|---|---|---|---|
  | 0.2 | 57.2 | +12.2% | +13.9% | 1.57% |
  | 1.0 | 52.3 | −6.9% | +2.7% | 2.49% |

  Your CDEF's median L\* is 53.4.
- Blown pixels fall as gamma falls, even though the image gets brighter, probably (not verified) because CDEF's percentile
  stretches renormalise the range. A low gamma is not "safer", though: it raises the whole image by up
  to 4 L\*. That would invite the objection that the gains come from brightening. Gamma 0.6 stays close to
  your CDEF's brightness (54.2 vs 53.4).

**beta and the window move URanker and blown pixels in opposite directions.**
- A larger beta raises URanker (+9.1% to +14.8% from beta 1.5 to 3) and blown pixels (1.95% to 2.34%).
- A larger window raises URanker up to window 35 while blown pixels fall.

MLLE's values (beta 2, window 25) sit in the middle of both ranges. No setting in the swept ranges turns
any metric's sign against your CDEF except FDUM and UCIQE, which move by a few percent either way.

**Caveat.** These are sample means (141 images), so differences below about 1% are within noise. No
significance tests were run on the sweep.
