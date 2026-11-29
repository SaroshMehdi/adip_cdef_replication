# The authors' CDEF code on the 141-image sample

The authors' released MATLAB code (github.com/bilityniu/CDEF, `demo_img.m`, unchanged; called through
`comparison/cdef_authors.m`) on the same 141 images as our sample runs, scored with the same metric code.

## Means over the 141 images

| Version | UCIQE | FDUM | CEIQ | CCF | URanker | Pale cyan-white % | Blown % | Images > 0.5% pale cyan |
|---|---|---|---|---|---|---|---|---|
| CDEF, authors' code | 0.6320 | 0.7596 | 3.5405 | 46.5202 | 2.4524 | 0.25 | 3.16 | 19 |
| CDEF, ours | 0.6335 | 0.7352 | 3.5659 | 44.4928 | 2.4331 | 0.23 | 2.13 | 18 |
| Proposed | 0.6308 | 0.7477 | 3.5908 | 47.8151 | 2.7260 | 0.24 | 2.15 | 18 |

## Paired tests (two-sided Wilcoxon over the 141 images)

| Comparison | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|
| CDEF, ours vs CDEF, authors' code | +0.2%, 53% higher, p=0.089 | -3.2%, 22% higher, p=1.3e-13 | +0.7%, 72% higher, p=3.5e-10 | -4.4%, 27% higher, p=5e-10 | -0.8%, 41% higher, p=0.08 |
| Proposed vs CDEF, authors' code | -0.2%, 38% higher, p=0.023 | -1.6%, 45% higher, p=0.019 | +1.4%, 87% higher, p=6.1e-19 | +2.8%, 57% higher, p=0.022 | +11.2%, 92% higher, p=2.3e-21 |

## Per dataset, vs the published CDEF (sample means; the published values are full-set means)

| Set (n) | Version | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|---|
| UIEB (60) | published (full set) | 0.6468 | 0.8307 | 3.5544 | 45.1072 | 2.3990 |
| | CDEF, authors' code | 0.6409 | 0.8412 | 3.5160 | 43.4993 | 2.2908 |
| | CDEF, ours | 0.6418 | 0.8115 | 3.5304 | 40.3538 | 2.2601 |
| C60 (20) | published (full set) | 0.6315 | 0.5832 | 3.4867 | 36.0389 | 1.8214 |
| | CDEF, authors' code | 0.6339 | 0.6603 | 3.4621 | 37.8578 | 1.7661 |
| | CDEF, ours | 0.6359 | 0.6432 | 3.4743 | 37.2551 | 1.7527 |
| EUVP (31) | published (full set) | 0.6367 | 0.7062 | 3.6076 | 57.8109 | 3.3213 |
| | CDEF, authors' code | 0.6393 | 0.7805 | 3.5789 | 60.1993 | 3.1357 |
| | CDEF, ours | 0.6422 | 0.7527 | 3.6261 | 58.0167 | 3.0837 |
| UCCS (30) | published (full set) | 0.6077 | 0.5925 | 3.6328 | 43.7368 | 2.5748 |
| | CDEF, authors' code | 0.6056 | 0.6411 | 3.6020 | 44.2019 | 2.5269 |
| | CDEF, ours | 0.6064 | 0.6258 | 3.6357 | 43.6214 | 2.5603 |

Pixel agreement, authors' code vs ours: mean |difference| 6.63 grey levels (median 5.96, max 19.39; 0-255).

Largest differences: UIEB 332_img_ (19.4), EUVP test_p502_ (15.7), EUVP test_p551_ (13.9), UIEB 28_img_ (13.5), EUVP test_p79_ (13.0).

## Reading

1. **Our CDEF matches the authors' code on the main metric.**
   - URanker −0.8%, not significant (p = 0.08). UCIQE +0.2% (n.s.), CEIQ +0.7%.
   - Ours is lower on FDUM (−3.2%) and CCF (−4.4%), and its outputs are less bright: 2.1% blown pixels
     against 3.2%. The mean pixel difference is 6.6 grey levels out of 255.
2. **The FDUM gap to the published table is in the authors' own code too.** On this sample, the
   authors' released code scores FDUM above their published full-set value on every set: UIEB +1.3%,
   C60 +13%, EUVP +10.5%, UCCS +8.2%. Ours is below the authors' code on all four. So our full-set
   FDUM gap (UCCS +9.2%) is not a reproduction error: **the authors' released code does not reproduce
   their own FDUM column either.** These are sample means against full-set means, so treat the size of
   the gaps as approximate.
3. **The proposed method beats the authors' code itself.** URanker is up 11.2% and higher on 92% of
   images (p = 2e-21). CEIQ is up 1.4% (87% of images) and CCF up 2.8%. FDUM is 1.6% lower and UCIQE
   0.2% lower. So the gain is not an artifact of our reimplementation; it holds against the authors'
   own implementation.
4. **Pale cyan-white pixels:** the counts (19 / 18 / 18 images) cannot separate the posterised blotches
   from naturally pale-blue sand and water. The authors' outputs are brighter and have more of the
   latter. The distinct cyan blobs of `results_reproduction.md` Sec. 5 (e.g. EUVP test_p263_, sand at the
   bottom right) appear in ours and not in theirs. Use visual examples for this, not the count.
