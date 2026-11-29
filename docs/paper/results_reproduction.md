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

**Update (141-image sample, all four sets; `results_authors_code.md`):** the authors' released code, run
unchanged, scores FDUM above their published table on every set: UIEB +1.3%, C60 +13%, EUVP +10.5%,
UCCS +8.2%. Our FDUM is below theirs on all four.

**For the paper:** state that the published FDUM column is not reproduced by the authors' own released
code either, and that our implementation is closer to it than their code is. This explains the UCCS gap
(+9.2%) as far as it can be explained without the authors' original outputs.

## 4. CDEF's ablation (Table IV)

See `results_cdef_ablation.md`. The full model matches; several ablation rows do not, and CDEF does not
say how each module was removed.

## 5. The cyan blotches come from Eq. 2; the authors' code never applies it (2026-11-29)

Our CDEF shows pale cyan-white blotches in bright sand and water (e.g. EUVP test_p158_, test_p98_,
test_p494_, UIEB 479_img_). The authors' code, run on the same image, does not
(`figures/where_it_differs.jpg`). Traced stage by stage on EUVP test_p158_:

1. **BIMEF output:** the same in both (mean difference 0.002). In bright sand it has already clipped
   green and blue to 1, while red stays near 0.6 (cyan-white).
2. **Colour compensation (Eqs. 1–2):** ours leaves those pixels uncompensated. That is what Eq. 2 asks:
   M = 0 where the mean intensity is above 0.85, to keep light sources. So they stay cyan (2.5% of
   pixels). The authors' code compensates them, and they turn neutral (0%).
3. **Why:** a bug in `lib/color_correct_3C.m`:

   ```matlab
   im_gray(im_gray>0.85) = 0;
   im_gray(im_gray<=0.85) = 1;
   ```

   The second line also sets the pixels just zeroed to 1, so the mask is 1 everywhere (checked in
   MATLAB: [0.2 0.9; 0.86 0.5] becomes all ones). **The released code never applies Eq. 2.**
4. **Test:** with the mask forced to 1, our pipeline reproduces the authors' result on this image. The
   compensated image is within 0.003 of theirs, with no blotches in the output.

**Consequences:**
- **The blotches come from following Eq. 2 faithfully on top of BIMEF's clipping.** They are not in
  the authors' released results, so the paper must not call them "CDEF's artifacts" without this
  explanation. Earlier notes (`results_audit.md` item 5, `docs/lc_position_justification.md`) that
  attribute them to CDEF need this caveat.
- **The published scores were presumably made with the code's behaviour** (no mask).
  `config.yaml` follows Eq. 2. Switching the mask off was tested on the 141-image sample
  (`results_nomask.md`). Every metric changes by 0.5% or less, the gaps to the published scores do not
  close (FDUM on UCCS +9.2% -> +9.1%), and the proposed method is unaffected. Eq. 2 is kept.
- **The LC fix removes these blotches** in such images (`figures/final_audit_most_blown.jpg`): the
  brightest-channel illumination does not clip G and B the way BIMEF does.
