# Reproduction checks (for Sec. III of the paper)

## 1. Scoring: identical to CDEF's

Our metric code on the **raw** images is compared with CDEF's published "Raw" row (Tables I–II), on all
1,765 images:

| Set | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|
| EUVP | 0.5498 / 0.5498 | 0.4451 / 0.4451 | 3.1454 / 3.1454 | 30.2663 / 30.2674 | 1.2686 / 1.2629 (+0.4%) |
| UIEB | 0.5196 / 0.5196 | 0.4470 / 0.4470 | 3.0644 / 3.0644 | 20.5112 / 20.5141 | 0.3600 / 0.3600 |
| C60 | 0.4800 / 0.4800 | 0.2697 / 0.2697 | 2.9000 / 2.9000 | 17.3015 / 17.3162 | −0.3182 / −0.3184 |
| UCCS | 0.4111 / 0.4111 | 0.2065 / 0.2065 | 2.6583 / 2.6583 | 12.7528 / 12.7529 | −0.9435 / −0.9443 |

Cells read ours / published.

- UCIQE, FDUM and CEIQ agree to four decimals on every set.
- CCF agrees within 0.1%; URanker within 0.4% (GPU and library versions).

So the data and the metric code are CDEF's. **The published scores of the other 15 methods in CDEF's
tables can be compared directly with ours** (`results_comparison.md`).

## 2. Our CDEF vs the published CDEF

| Set | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|
| EUVP | +0.8% | +3.4% | +0.0% | +0.9% | −0.8% |
| UIEB | −0.0% | +2.7% | +0.7% | −3.4% | −0.3% |
| C60 | −0.3% | +2.5% | +0.4% | −2.4% | +1.6% |
| UCCS | +0.6% | **+9.2%** | +0.3% | −0.9% | +1.4% |

Since the scoring is identical (Sec. 1), these differences come from the enhancement. URanker is within
1.6% on every set.

## 3. The FDUM difference

FDUM is higher than published on every set: 2.5–3.4%, and 9.2% on UCCS. On the authors' own released
sample outputs (60 UIEB and 20 C60 images from their code release), scored with the same code, our CDEF
scores **lower** FDUM than the authors' outputs:

| Set | Our FDUM | Authors' FDUM | Change |
|---|---|---|---|
| UIEB | 0.8115 | 0.8412 | −3.5% |
| C60 | 0.6432 | 0.6603 | −2.6% |

The other metrics on these images differ as follows:

| Set | UCIQE | CEIQ | CCF | URanker |
|---|---|---|---|---|
| UIEB | +0.1% | +0.4% | −7.2% | −1.3% |
| C60 | +0.3% | +0.4% | −1.6% | −0.8% |

If these samples are representative, the authors' released outputs would score about 6% **above** their
own published FDUM. Their released outputs and their published table therefore do not agree on FDUM, and
a higher FDUM than the table is no sign that our CDEF over-sharpens.

**For the paper:**
- State the FDUM difference and this check.
- Say that the UCCS gap (+9.2%) is not explained: the authors released no UCCS outputs to compare with.
- Do not claim to know its cause.

## 4. CDEF's ablation (Table IV)

See `results_cdef_ablation.md`. The full model matches; several ablation rows do not, and CDEF does not
say how each module was removed.
