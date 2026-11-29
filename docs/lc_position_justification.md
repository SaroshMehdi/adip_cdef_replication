# Local contrast position: justification (draft)

**Decision (2026-11-29): the proposed method applies the local contrast on the fused output, as MLLE
itself does** (`mlle_output.yaml`, `icsp_mlle.yaml`). F1/F2 (`mlle_inputs.yaml`) stays in the ablation
as the alternative with more detail and more clipped highlights. Sections 2-4 below explain why
neither a fifth input nor F1/F2 is used.

Draft for the write-up. Numbers are from the 141-image sample (UIEB every 15th, C60 every 3rd,
EUVP every 17th, UCCS every 10th image) unless marked "full". All evaluation is no-reference.

## 1. What is used from MLLE

Only the locally adaptive contrast enhancement of MLLE (Zhang et al., IEEE TIP 31, 2022,
Sec. III-C-1, Eqs. 10-14), on CIELAB L* only; a* and b* are kept. MLLE's colour correction and its
final a*/b* balance (Eq. 17) are not used. Call it "MLLE's locally adaptive contrast enhancement",
not "MLLE".

| Setting | Value | Source |
|---|---|---|
| Window | 25 x 25 | MLLE Sec. IV-A |
| beta (cap on the gain alpha) | 2 | MLLE Eq. 13 |
| Spread | standard deviation | Eq. 11 prints the variance; the authors' code matched std on every setting tried |
| Guided filter | radius 4, eps 1e-3 | not given in MLLE |

## 2. Why not as a separate fusion input (the Ancuti design)

Ancuti et al. (IEEE TIP 27(1), 2018) add detail by deriving a sharpened image as one fusion input.
CDEF's weight is the product of contrast (|Laplacian of Y|), saturation, saliency and exposure (CDEF
Eqs. 7-11, after Mertens et al.). What decides an input's weight is measured on the 141-image sample,
main code unchanged (`docs/paper/results_fusion_weights.md`, `scripts/fusion_weights.py`):

| Input | Weight share (4 inputs) | Weight share (with F5) | Contrast / base | Saliency / base |
|---|---|---|---|---|
| F1 (statistic TM) | 15.3% | 13.0% | | |
| F2 (gray-world TM) | 12.8% | 10.8% | | |
| F3 (CBM) | 36.9% | 31.9% | 2.88 | 1.74 |
| F4 (IDE) | 35.0% | 31.0% | 1.83 | 1.84 |
| F5 = MLLE step on the base | - | 13.4% | 1.20 | 1.10 |

The base is F1 if the image is greenish, else F2. Saturation is the same for every input (ratio 1.00),
and exposure differs by less than 15%.

- **Contrast and saliency decide the weights.** CBM and IDE sharpen fine detail and raise the
  pixel-scale Laplacian (the contrast weight) about 3x and 2x. MLLE's step works on a 25-pixel window,
  caps its gain at 2 and is smoothed by a guided filter, so it raises it by only 20%.
- **F5 therefore gets about the weight of the image it comes from** (13.4%, against 12.4–13.5% for the
  base), not the weight of the detail inputs.
- **The output barely changes:** mean |change| 0.007 on a 0–1 scale, at most 0.030.

So in CDEF the fusion favours the inputs with the strongest pixel-scale detail, and a mid-scale contrast
step does not compete with CBM and IDE as a separate input.

An earlier draft said F5 loses because the weight is a product and F5 "keeps the low saturation and
saliency of the tone maps". The measurement does not support the saturation part, and the product form
is not the cause. Whether F5 would get more weight if the weights were summed, as Ancuti et al. do, was
not tested. Do not write that comparison as a finding.

## 3. Where the F1/F2 enhancement acts

With `at: f1f2`, the enhanced F1/F2 is also the base that CBM (F3) and IDE (F4) are computed from,
and F3 + F4 hold about 70% of the fusion weight. Enhancing only that base (F1, F2 left as in CDEF)
reproduces 78% of the change F1/F2 makes (median; IQR 70-83%) and nearly the same metrics. The
accurate description is therefore: **local contrast is restored on the tone-mapped image before
CDEF's colour (CBM) and dehazing (IDE) stages, which then build on it.**

## 4. Position ablation (CDEF's own LC, same settings at every position)

Change vs your CDEF on the same 141 images:

| Position | UCIQE | FDUM | CEIQ | CCF | URanker | URanker improved | Blown pixels |
|---|---|---|---|---|---|---|---|
| Your CDEF | - | - | - | - | - | - | 2.13% |
| F1/F2 | -0.4% | +5.9% | +0.5% | +10.1% | +10.4% | 97% | 3.48% |
| Base only (F3, F4) | -0.3% | +6.0% | +0.7% | +9.1% | +9.6% | 96% | 2.93% |
| Fifth input F5 | -0.3% | -2.5% | +0.0% | -1.9% | -0.2% | 37% | 1.97% |
| Output (as in MLLE; chosen) | -0.3% | +1.1% | +0.6% | +6.8% | +8.7% | 99% | 2.19% |

Blown = all channels >= 250. Figures: `figures/lc_position_sample.jpg`, `figures/lc_position_crops.jpg`,
`figures/f5_sample.jpg`.

**The trade-off, stated plainly.** Before CBM/IDE, the enhancement is amplified by the later
stages: detail and colourfulness rise much more than on the output (FDUM +5.9% vs +1.1%, CCF +10.1%
vs +6.8%), but so do clipped highlights (3.48% vs 2.19%; the output position barely adds any).
URanker is similar (+10.4% vs +8.7%). The crops show it: on bright sand and shells, F1/F2 turns
more texture white than the output position does.

## 5. Why the output position (the decision)

- **It is where MLLE applies it.** The step is taken from MLLE, which uses it as its last stage;
  keeping that position needs no new design argument.
- **It keeps highlights.** On the sample it adds almost no blown pixels (2.19% vs 2.13% for your
  CDEF), while F1/F2 adds 1.4 points, because CBM and IDE amplify an enhancement made before them.
- **It was chosen against the higher URanker.** F1/F2 scores +10.4%, the output +8.7%. The choice
  follows the source method and a visible artifact, not the main metric.
- **What it gives up:** less added detail and colourfulness (FDUM +1.1% vs +5.9%, CCF +6.8% vs
  +10.1%). Report F1/F2 in the ablation as that alternative.

## 6. What must be disclosed

- The F1/F2 position was first picked on a dev set by URanker (+8.9% vs +8.1% for the output) and
  later replaced by the output position for the reasons above. Every position whose enhancement
  reaches the output (F1/F2, base only, output) raises URanker by 8.7-10.4%; only the fifth input,
  which the fusion ignores, does not.
- Do not claim that one position amplifies noise or JPEG blocks less than another. A block-edge
  ratio (gradient across 8-px boundaries / elsewhere) cannot separate them, because it also drops
  whenever texture is amplified.
- Post-processing also amplifies what CDEF already gets wrong (e.g. its cyan/pink blotches in bright
  water, UIEB 479_img_, EUVP test_p494_). Check these in the full run.

## 7. Full-dataset check of the decision (1,765 images)

The sample result holds on the full sets (`docs/paper/results_audit.md`, `docs/paper/results_ablation.md`).

| Version | Mean blown | Images with blown +5pp or more | Images with blown +2pp or more |
|---|---|---|---|
| Your CDEF | 2.28% | - | - |
| LC fix + local contrast on F1/F2 | 3.78% | 59 | 564 |
| LC fix + local contrast on the output (proposed) | 2.19% | 13 (all EUVP) | 109 |

Against your CDEF, the proposed method raises URanker by these amounts:

| Set | Proposed (output) | F1/F2 setting |
|---|---|---|
| UIEB | +11.3% | +12.8% |
| C60 | +20.4% | +21.6% |
| EUVP | +7.2% | +8.0% |
| UCCS | +11.2% | +11.8% |

On the full sets the output position gives up only 0.6–1.5 points of URanker and avoids most of the
added clipping.

## 8. Limitations to report

- **Cyan water from the LC fix:** 20 of 1,765 images with 10 or more points more vivid-cyan pixels. Local
  contrast adds none.
- **Whitened sand in EUVP:** 13 images with 5 or more points more blown pixels. It starts with the LC fix
  (e.g. test_p494_ 1.1% → 8.7%), and local contrast compounds it (→ 11.2%).
- **Local contrast amplifies what the earlier stages leave,** including CDEF's own blotches (UIEB 479_img_).
