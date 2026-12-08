# CDEF

The implementation of CDEF, built to reproduce the scores printed in the paper:

> J. Yuan, Y. Zhang, Z. Cai, "Underwater Scene Enhancement via Adaptive Color Analysis and Multispace Fusion," *IEEE Journal of Oceanic Engineering*, vol. 50, no. 4, pp. 2516–2528, Oct. 2025.

It holds two settings files:

- [`paper_only.yaml`](paper_only.yaml) takes every value from the CDEF paper, and implements the three methods it uses without settings (BIMEF, CBM and IDE) from their own papers. On a fixed 80-image sample it scores well below the paper: about 25% on CCF and 9% on FDUM and URanker.
- [`config.yaml`](config.yaml), the default, starts from `paper_only.yaml` and changes a few settings to the authors' released code. It is the mix whose scores are closest to the paper's Tables I, II and IV.

[NOTES.md](NOTES.md) explains each module: the method it implements, and the reasoning behind choices the papers leave open.

## Results

All scores use the metric authors' own code, on every image of each dataset. The gap to the paper is in brackets.

| Dataset | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|
| UIEB (890) | 0.6466 (−0.0%) | 0.8534 (+2.7%) | 3.5801 (+0.7%) | 43.5743 (−3.4%) | 2.3916 (−0.3%) |
| C60 (60) | 0.6293 (−0.3%) | 0.5975 (+2.5%) | 3.4991 (+0.4%) | 35.1890 (−2.4%) | 1.8499 (+1.6%) |
| EUVP (515) | 0.6416 (+0.8%) | 0.7299 (+3.4%) | 3.6080 (+0.0%) | 58.3126 (+0.9%) | 3.2939 (−0.8%) |
| UCCS (300) | 0.6112 (+0.6%) | 0.6471 (+9.2%) | 3.6424 (+0.3%) | 43.3472 (−0.9%) | 2.6113 (+1.4%) |

UCIQE, CEIQ and URanker are within 2% of the paper on all four datasets, and CCF within 3.4%. FDUM is 2.5–3.4% high on three datasets and 9.2% high on UCCS. The authors' released code, run unchanged, is also about 6% high on FDUM (UIEB 0.8859, C60 0.6182).

Fusing in YCbCr instead of YUV lowered FDUM by 2–3 percentage points and raised URanker by 1–2, at a cost of 0.9–1.6 points of CCF. With YUV the gaps were: UIEB FDUM +4.6%, CCF −1.8%, URanker −1.6%; UCCS FDUM +12.6%.

### Ablation (Table IV, UIEB, 890 images)

Each cell is the change from the full model, ours / paper.

| Row | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|
| w/o LC | −1.8% / −1.3% | −9.2% / −9.7% | −0.2% / −0.2% | −9.7% / −10.8% | −2.6% / −6.6% |
| w/o TM | −12.0% / −6.0% | −23.4% / −15.9% | −6.8% / −4.6% | −31.7% / −17.3% | −27.4% / −19.0% |
| w/o CBM | +0.0% / +0.3% | −6.6% / −2.3% | −0.9% / −0.4% | −5.8% / −1.8% | −3.9% / −3.5% |
| w/o IDE | −1.8% / −4.0% | −8.3% / −15.2% | +0.4% / −0.7% | −7.2% / −23.9% | −3.9% / −17.8% |
| MEF in RGB | −1.2% / −3.7% | −7.4% / −13.6% | −1.2% / −3.2% | −14.1% / −26.4% | −6.9% / −16.1% |
| MEF in Lab | −1.4% / −3.4% | −7.3% / −15.4% | −0.8% / −1.4% | −6.3% / −17.0% | −4.2% / −11.1% |

Every row moves in the paper's direction on FDUM, CCF and URanker. LC is close to the paper, and CBM matches it on URanker but drops more on FDUM and CCF. TM drops more than the paper's, and IDE, RGB and Lab drop a third to a half as much. The paper does not say how it removed a stage; the readings used are:

| Row | Reading (configs in [`ablation/`](ablation)) |
|---|---|
| w/o LC | BIMEF skipped |
| w/o TM | F1 = F2 = the compensated image |
| w/o CBM | F3 left out; three inputs are fused |
| w/o IDE | F4 replaced by the tone-mapped image it would have dehazed |
| MEF in RGB | Mertens et al.'s weights on RGB |
| MEF in Lab | The YUV weights on CIELab as it is (L in 0–100) |

## What the default config changes from the papers-only settings (mostly taken from the authors' code)

| Setting | Papers only | Default |
|---|---|---|
| BIMEF | λ = 1, exact solve at full size | Its released code: λ = 0.5, illumination solved at half size with an approximate conjugate-gradient solve |
| IDE | The IDE paper's Algorithm 1 | The code shipped with CDEF: ambient light from a 10 × 10 local minimum, t_min searched at full size, box-smoothed t |
| CBM output | Clipped to [0, 1] | Not clipped |
| Fusion measures (Eqs. 7–9) | On values in [0, 1] | On 8-bit values, the range Eq. 6 maps to. Not from the authors' code, which takes them on [0, 1] (`im2double`, then `rgb2ycbcr`) |
| Saliency (Eq. 9) | No blur | 3 × 3 Gaussian first |
| Brightness weight | None | Each input's weights scaled by mean(Y)² (Wang et al. [33]) |
| Fusion colour space | YUV, as the paper says | YCbCr as MATLAB's `rgb2ycbcr` defines it: studio range, Cb and Cr centred on 128/255. The weights of Eqs. 7–10 are taken on Y, Cb and Cr, so Eq. 8's saturation is nearly constant |

The fusion keeps the paper's ε = 0.1, exponents of 1 and pyramid depth. The authors' code squares the contrast and saliency weights and uses ε = 1e-12; those are not used here.

## Usage

Run from the project root. Enhance one image or a folder:

```bash
python -m cdef_paper --input data/UIEB/raw --output outputs/UIEB
```

Enhance whole datasets into `outputs/cdef_paper/<dataset>/`, then score them with the metric scripts in [`metrics/`](../metrics):

```bash
python -m cdef_paper.run_dataset --dataset UIEB C60 EUVP UCCS --workers 8
```

Add `--config cdef_paper/paper_only.yaml` for the papers-only settings, or `--config cdef_paper/ablation/wo_ide.yaml --method paper_abl_wo_ide` for an ablation row.

```bash
python -m metrics.score_all --methods cdef_paper --datasets UIEB C60 EUVP UCCS
```

```bash
python -m metrics.score_uranker --methods cdef_paper --datasets UIEB C60 EUVP UCCS
```

`--memory-gb` limits how many workers run together. The runner reserves 0.5 GB per megapixel for the default config (about 0.3 GB measured) and 4.5 GB for `paper_only.yaml`, whose luminance stage solves exactly at full size.

## Papers-only settings: what is as printed

This section and the next two describe `paper_only.yaml`.

| Stage | Source | Values |
|---|---|---|
| Tone test | CDEF Eq. 3, Algorithm 1 | Greenish if mean G > mean B: α = 0.5, β = 0.15. Otherwise bluish: α = 1.0, β = 0.3 |
| Luminance compensation | BIMEF paper, Eqs. 4–21 and Sec. V | λ = 1, ε = 0.001, μ = 0.5, window 5, a = −0.3293, b = 1.1258, T < 0.5 is under-exposed, k searched on a 50 × 50 copy, T solved at full resolution |
| Colour compensation | CDEF Eqs. 1–2 | Mask threshold 0.85, on a\* and b\* of CIELab |
| Tone maps F1, F2 | CDEF Eqs. 4–6 | a = 2, b = 0.01, output range 0 to 255 |
| CBM (F3) | CBM paper, Eqs. 5–11 | Hollow squares 15 × 15 and 5 × 5, ω = 0.1, n = 10 |
| IDE (F4) | IDE paper, Algorithm 1 | p1 = −0.397, p2 = 0.07747, patch 75 × 75, ε = 2%, δ = 4, ambient light from the dark channel, guided filter, golden-section search |
| Fusion | CDEF Eqs. 7–14 | YUV, Ws = \|U\| + \|V\| + 1, saliency without blur, all exponents 1, ε = 0.1, n = ⌊log2 min(h, w)⌋ levels, Eq. 14 at every level |

## Where the printed equation contradicts the text

In four places the paper's equation and the sentence beside it disagree. The sentence is followed.

| Equation | Printed | Text | Used |
|---|---|---|---|
| Eq. 4 | σ is called the "variance" | Limits are μ ± aσ | Standard deviation, which has the units of the mean |
| Eq. 7 | Kernel [0 1 0; −1 4 −1; 0 −1 0] | "A Laplacian filter" | [0 −1 0; −1 4 −1; 0 −1 0]. The printed entries sum to 2, so it would respond to flat regions |
| Eq. 10 | ϕ = 2, σ = 0.5 | "A well-exposed pixel tends to have a value of 0.5 [34]" | ϕ = 0.5, σ = 0.2, the values of Mertens et al. [34] |
| Eq. 11 | (W_k + ε) / (Σ W_j + ε) | "To ensure the final weight in fusion is 1" | (W_k + ε) / Σ (W_j + ε), which sums to 1 |

## Gaps: what no paper gives

| Gap | Choice | Reason |
|---|---|---|
| Gaussian G of Eq. 1 (CDEF gives no size) | σ = 1 pixel | The authors' code, the only source. It fits Fig. 4, where α = β = 1 gives a nearly grey image |
| Eq. 1 applies G to the channel; the text says G smooths the mask | Both are smoothed | Satisfies both; the difference is negligible |
| Eq. 3 when mean G = mean B | Bluish | The else branch of Algorithm 1 |
| Lab and YUV definitions | sRGB with D65 white; BT.601 YUV | The standard definitions |
| Eq. 5 "gray average value" | Mean over all three channels | Gray-world assumption |
| Eq. 5 quantile level outside [0, 1]; Eq. 6 with an empty range | Level clamped; channel left unchanged | Avoids division by zero |
| Eq. 13 "5 × 5 Gaussian kernel" | Binomial [1 4 6 4 1] / 16 along both axes | The standard pyramid kernel |
| BIMEF: range of the exposure ratio k | [1, 7] | The BIMEF paper gives none and a bounded search needs one. This is the limit in BIMEF's released code |
| BIMEF: image with no under-exposed pixel | Left unchanged (k = 1) | Nothing to compensate |
| BIMEF: output range | Clipped to [0, 1] | It is an image |
| BIMEF: solver | Exact sparse solve of Eq. 10 | The paper's conjugate-gradient solver approximates the same solution |
| CBM: meaning of "transformed n times" | Each filter applied to its own previous output | The element sizes are fixed |
| CBM: adaptive contrast stretch (second half of the CBM paper) | Not used | CDEF cites CBM for contours only; F2 is already that stretch |
| CBM: values pushed outside the image range | Clipped to [0, 1] (`cbm: clip`) | F3 is an image |
| IDE: dark-channel settings | 15 × 15 patch, brightest of the top 0.1% | He et al., which the IDE paper cites for this step |
| IDE: guided filter | Grey guide, radius 37 (half a patch), ε = 0.001 | Not given |
| IDE: search range of t_min | [0.05, 0.95] | Not given |
| IDE: Eq. 22 | argmin of \|clipped share − 2%\| | The printed signed form has no minimum |
| IDE: range of t | [t_min, 1] | Eq. 17 gives t above 1 in dark patches |
| IDE: Eq. 20 divides by ln t | Divides by f(t) of Eq. 13 (`ide: recovery`) | t was solved with f(t) in place of ln t. f(1) = −0.368 but ln 1 = 0, so the printed form divides by almost zero in dark patches |
| IDE: second Φ of Eq. 20 | Â and Î swapped back | Inverting Eq. 8 gives this order |
| How Table IV removes a stage | See the ablation readings above | Not described in the paper |

Every choice is a value in [`paper_only.yaml`](paper_only.yaml), marked with its source.

## Layout

| File | Contents |
|---|---|
| `pipeline.py` | Algorithm 1 and the fusion; config loading |
| `discrimination.py` | Greenish / bluish test (Eq. 3) |
| `luminance.py` | BIMEF from its paper |
| `luminance_code.py`, `resize.py` | BIMEF as in its released code, and the bicubic resize it uses |
| `color_compensation.py` | Eqs. 1–2 |
| `tone_mapping.py` | F1 and F2 (Eqs. 4–6) |
| `cbm.py` | F3 from the CBM paper |
| `ide.py` | F4 from the IDE paper |
| `ide_code.py` | IDE as in the code shipped with CDEF |
| `fusion.py` | Eqs. 7–14 |
| `color_spaces.py`, `image_io.py` | Lab, YUV and YCbCr conversions, image files |
| `NOTES.md` | How each stage works and why it is written the way it is |
| `paper_only.yaml` | Every papers-only parameter and where it comes from |
| `config.yaml` | The default: `paper_only.yaml` with the changes above |
| `ablation/` | One config per row of Table IV |
| `run_dataset.py` | Enhance a dataset in parallel |
| `../tests/` | Unit tests |
