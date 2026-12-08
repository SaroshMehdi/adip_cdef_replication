# Implementation notes

The background and reasoning behind each module, moved out of the code so the source files hold only what the code needs. [README.md](README.md) has the settings tables, the ablation readings and the list of gaps; this file explains each stage and why it is written the way it is.

Equation numbers refer to the paper named under each module.

## `pipeline.py`: Algorithm 1 and the fusion

- **Configs.** Each section of a YAML config holds keyword arguments for one stage. A config can name a `base` config (relative to its own folder). The base's sections are then updated with the file's own values, so a variant lists only what it changes.
- **Two versions of BIMEF and IDE.** `"paper"` follows the cited paper and `"code"` follows the code shipped with the authors' release. The `methods` section picks one, and its settings are in the section of the same name (`luminance` / `luminance_code`, `ide` / `ide_code`). `luminance: icsp` swaps in ICSP's illumination step (Hou et al. 2024), which is not in CDEF.
- **Order of the stages.** The tone is decided on the raw image (Eq. 3), before luminance and colour compensation. CBM and IDE work on the tone map that suits the tone: F1 if greenish, F2 if bluish.
- **Ablation (Table IV).** The paper does not say how it removed a stage. These are the readings closest to its table: without TM, F1 = F2 = the compensated image; without CBM, its input is left out; without IDE, the fourth input is the tone-mapped image it would have dehazed.
- **Local contrast (`local_contrast.at`).** This is MLLE's step (Zhang et al. 2022) and is not in CDEF. `f1` and `f1f2` apply it to the tone-mapped inputs before CBM and IDE use the base. `output` applies it after the fusion, which is where MLLE puts it.
- **`debug`.** `enhance` returns every intermediate image (F1–F4, the fusion weights and so on), for figures like the paper's Fig. 2.

## `discrimination.py`: tone test (CDEF Eq. 3)

An image is greenish if mean(G) > mean(B). Otherwise it is bluish, which is Algorithm 1's else branch and also covers a tie.

## `luminance.py`: BIMEF from its paper

CDEF's "simple light enhancement method" [36] is BIMEF (Ying, Li, Gao, "A Bio-Inspired Multi-Exposure Fusion Framework for Low-light Image Enhancement", arXiv:1711.00591). Every value is the one BIMEF prints in Sec. V: λ = 1, ε = 0.001, μ = 1/2, window 5.

The image P is fused with a brighter synthetic exposure g(P, k) of itself:

    R = W * P + (1 - W) * g(P, k),   W = T^mu                    (Eqs. 4-5)

T is a smoothed illumination map, so well-lit pixels keep their value and dark ones take the brighter exposure.

- **Illumination map T.** T starts as the largest of R, G and B at each pixel (Eq. 6) and is smoothed where the image has no structure (Eqs. 7–10), at full resolution.
- **Solver.** Eq. 10 is solved exactly by sparse factorisation. The paper uses a preconditioned conjugate-gradient solver for speed, but the solution of the system is the same. The factorisation ordering suits a symmetric matrix.
- **Exposure ratio k.** k is chosen to give the under-exposed pixels (T < 0.5) the most entropy, and it is searched on a 50 × 50 copy (Sec. IV-C). The paper gives no range for k and does not cover an image with no under-exposed pixel. Here k is searched in [1, 7], the limit in BIMEF's released code, and an image with no under-exposed pixel keeps k = 1 (no change).

## `luminance_code.py`, `resize.py`: BIMEF as in its released code

The same model as `luminance.py`: g is a camera response model that simulates exposure ratio k, and k maximises the entropy of the under-exposed pixels. The implementation details follow BIMEF's released code, which the CDEF authors use:

- smoothness weights summed along a line of 5 pixels, with forward differences that wrap around the border;
- the system solved at half size by preconditioned conjugate gradients, with a modified incomplete Cholesky preconditioner. Each dropped fill value is moved onto the two affected diagonal entries, so L Lᵀ keeps the row sums of A. The solve stops at relative residual 0.1; if that is never reached, the iterate with the smallest residual is returned;
- unknowns ordered column by column, so the system is built on the transposed image and the x-edges run along axis 0;
- entropy taken on values quantised to 8 bits;
- antialiased bicubic resizing (`resize.py`).

**`resize.py`.** BIMEF's released implementation resizes with Keys' cubic kernel (a = −0.5). The kernel is widened by 1/scale when shrinking, so the result is antialiased, and borders are mirrored. OpenCV's bicubic resize does neither, so the resampling is done with sparse matrices: one matrix per axis, applied as a matrix product, with the axis that shrinks most done first. Duplicate (row, column) pairs that the mirroring creates are summed. A binary mask is resized the way an 8-bit image is: values 0 or 255, rounded and saturated after each pass, then thresholded at the middle.

## `luminance_icsp.py`: ICSP illumination (an extension, not in CDEF)

Hou, Li, Zhuang, Li, Sun, Li, "Non-Uniform Illumination Underwater Image Restoration via Illumination Channel Sparsity Prior", IEEE TCSVT 34(2), 799–814, 2024 (doi:10.1109/TCSVT.2023.3290363). It replaces BIMEF when chosen.

Only ICSP's illumination step is used. Its reflectance (CLAHE-guided R), transmission and dehazing parts are left out, since CDEF has its own colour and haze stages. In Retinex terms (Eq. 8) the image is I = B * R:

- **Initial illumination B̂.** The brightest HSI intensity in a patch (Eq. 7), shared by the three channels, so R̂ = I / B̂ keeps the colours (Eq. 9). It is smoothed by a guided filter (guide: the intensity) so its gradient has no block edges.
- **Guided gradient.** G = (1 + C) ∇B̂, with C = η · Norm(−log_σ |∇B̂|) (Eqs. 16–17). Weak illumination gradients are amplified, which brings out detail in dark regions.
- **Illumination B.** B minimises Eq. 14's illumination terms with R fixed at R̂ and no medium (t = 1): ½ |I − B R̂|² + α/2 |∇B − G|², solved by conjugate gradient. In matrix form, (Σ_c A_c² + α ∇ᵀ∇) B = Σ_c A_c I_c + α ∇ᵀG. Gradients are forward differences, zero at the last row and column (Neumann boundary).
- **Relighting.** The image is relit with the brightened illumination: I · B^γ / B̂. There is no exposure ratio k, so the stage returns k = 1.

Choices the paper leaves open (the authors' code is compiled MATLAB and was not used):

- **How the illumination is brightened.** Eq. 14's L0 term is meant to lift illumination below τ. But with ω ≤ 0 (ω = −15 in Algorithm 1), its exact minimiser is P = T(B) (Eq. 23's test always passes), so it has no effect and is left out. A gamma on B is used instead, as in Retinex methods such as LIME. ICSP gives no gamma, so it is a free parameter here. Matching the mean L\* of the authors' outputs for the two sample images in their repository needs a gamma of about 0.37 (Gl_70) and 0.8 (NF_420) with the HSI mean (less with `channel="max"`). Their outputs also include the dehazing stages, so this only bounds the range. γ = 0.6 lies inside it; see [results_gamma.md](../docs/paper/results_gamma.md) and the sweep in [results_sensitivity.md](../docs/paper/results_sensitivity.md).
- **Patch size and smoothing.** The patch size of Eq. 7 and the smoothing of B̂ are not given. He et al.'s 15 × 15 patch is used, and a guided filter, because the authors' utilities include one.

**Deviation (option `channel`).** Eq. 7 takes B̂ from the HSI intensity, the mean of R, G and B. In ICSP this is presumably harmless because its reflectance stage absorbs colour casts. Here the image is relit with B alone. Under a strong cast the mean is far below the dominant channel, so I / B̂ is well above 1 in that channel, and I · B^γ / B̂ exceeds 1 wherever (I / B̂) · B^γ > 1. On UIEB 909_img_, green is above 1 on 97% of pixels; on the 141-image sample, 70 images have more than 1% such pixels ([clipping_mean_vs_max.py](../docs/paper/scripts/clipping_mean_vs_max.py)).

`channel="max"` takes B̂ from the brightest of R, G and B instead, as LIME does (Guo, Li, Ling, IEEE TIP 26(2), 982–993, 2017, doi:10.1109/TIP.2016.2639450, Eq. 2; the text leading into Eq. 3 says this estimate "guarantees that the recovery will not be saturated"). Then B̂ ≥ max_c I_c (`initial_illumination` keeps B̂ at least the intensity) and B ≤ 1 (`illumination` clips it). So I_c · B^γ / B̂ ≤ B^γ ≤ 1 for every channel and pixel: the relit image never exceeds 1, and the channels keep their ratios.

## `color_compensation.py`: CDEF Eqs. 1–2

A colour cast shows up as a\* and b\* shifted away from zero. Following the 3C prior (opponent channels average to zero), part of that shift is removed:

    I_a' = I_a - alpha * M * G(I_a),   I_b' = I_b - beta * M * G(I_b)   (Eq. 1)

G is a Gaussian blur and M masks out light sources (Eq. 2). α and β come from the tone test (Eq. 3) and are stronger for bluish images.

- The paper gives no size for G. σ = 1 pixel is taken from the authors' code.
- Eq. 1 applies G to the channel, and the text says G smooths the mask, so both are smoothed.

## `tone_mapping.py`: F1 and F2 (CDEF Eqs. 4–6)

Both stretch each channel linearly so that a low limit maps to 0 and a high limit to 1 (Eq. 6). F1 takes its limits from the channel statistics (Eq. 4). F2 takes them from gray-world-scaled quantiles (Eq. 5), which stretches channels darker than the overall grey (usually red) more strongly.

- Eq. 4 calls σ the "variance". The standard deviation is used, since only it has the units of the mean.
- A channel with no usable range (high ≤ low) is left as it is, and the quantile level of Eq. 5 is clamped to [0, 1].

## `cbm.py`: F3, Contour Bougie Morphology

Yuan, Cao, Cai, Su, "An Underwater Image Vision Enhancement Algorithm Based on Contour Bougie Morphology", IEEE TGRS 59(10), 2021.

A top-hat is the difference between an image and its morphological opening (white top-hat: small bright details) or closing (black top-hat: small dark details). CBM collects these details over repeated filtering with hollow square ("contour") structuring elements and adds them back to the image, which sharpens object contours.

- The paper does not define Wh_i for i > 1 beyond "transformed n times". Here each filter is applied to its own previous output, so Wh_i = I − Mc(Mo(S_(i−1), b1), b2), and likewise for Bh_i.
- The paper does not say what happens to values pushed outside the image range. `clip=True` keeps F3 a displayable image in [0, 1]; the default config leaves it unclipped, as the authors' code does.

## `ide.py`: F4, IDE from its paper

Ju, Ding, Ren, Yang, Zhang, Guo, "IDE: Image Dehazing and Exposure Using an Enhanced Atmospheric Scattering Model", IEEE TIP 30, 2021. The steps are its Algorithm 1.

The enhanced scattering model (Eq. 8) is

    I = A * (ln t / ln t_min) * rho * t + A * (1 - t)

with ambient light A, transmission t and scene albedo ρ. Assuming each 75 × 75 patch has a mean albedo of 1/2 gives t in closed form (Eqs. 12–17). The only free parameter, t_min, is set per image so that 2% of the recovered values fall outside [0, 1] (Eq. 22). It is found by golden-section search, the search Algorithm 1 names, on a copy downsampled by δ = 4.

- **Printed in the paper:** p1, p2, ε = 2%, δ = 4, the 75 × 75 patch.
- **Not given there, and chosen here:** the dark-channel settings for the ambient light (Step 1, "via [17]", He et al.: the brightest of the 0.1% of pixels with the largest dark channel, 15 × 15 patch); the guided filter (grey guide, radius of half a patch, ε = 0.001); the search range of t_min, [0.05, 0.95]; and t limited to [t_min, 1].
- **Eq. 20 (`recovery`).** Eq. 20 prints ln(t). But t was solved with f(t) from Eq. 13 in place of ln(t) (Eqs. 14–17), and f fits ln badly near t = 1 (f(1) = −0.368, while ln 1 = 0), so the printed form divides by almost zero in dark patches. `"rational"` uses f(t) here too, which returns each patch to its assumed mean albedo of 1/2. `"log"` is the printed form; with it, t is capped at 0.99 because ln 1 = 0.

## `ide_code.py`: IDE as in the code shipped with CDEF

The same model as `ide.py`. The details follow the IDE code shipped with CDEF:

- **Ambient light**, per channel: the largest value of the channel's local minimum over a 10 × 10 neighbourhood (Meng et al.'s estimate).
- **Two-step t_min search (Eq. 22).** First find the t_min with the fewest clipped values. Then, below it, bisect for the t_min whose clipped share is ε above that minimum (a lower t_min means stronger dehazing). `tmin_offset` (0.02) is added to the result, as in the shipped code. The search runs on a copy downsampled by δ, as in Ju's paper; the shipped code searches at full size, which is about ten times slower.
- **Recovery** uses f(t) in place of ln(t), the function t was solved with, so a pixel with t = t_min keeps a gain of 1.
- **Smoothing of t.** A box filter applied twice, counting only pixels inside the image. This is what the shipped guided filter reduces to.
- **No clipping.** The albedo is not clipped, so values just outside [0, 1] reach the fusion.

## `fusion.py`: multiscale exposure fusion (CDEF Eqs. 7–14)

Each input gets a per-pixel weight from four measures: contrast, saturation, saliency and exposure. The weights are normalised to sum to 1, and the inputs are blended level by level, with Laplacian pyramids of the images and Gaussian pyramids of the weights.

Everything is as printed (YUV, all exponents 1, ε = 0.1, Eq. 12's depth, Eq. 14 at every level), except three equations whose printed form contradicts the sentence next to them. Those follow the sentence:

- **Eq. 7.** The paper prints the kernel [0 1 0; −1 4 −1; 0 −1 0]. Its entries sum to 2, so it is not the Laplacian the text names, and it would respond to flat regions. The sign of the top entry is taken as a misprint.
- **Eq. 10.** The paper prints ϕ = 2, σ = 0.5, but says "a well-exposed pixel tends to have a value of 0.5" and cites Mertens et al. [34], whose values are ϕ = 0.5, σ = 0.2. Those are used.
- **Eq. 11.** As printed, the divisor is (Σ_j W_j + ε), which does not sum to 1 over the inputs. The text says the weights are normalised "to ensure the final weight in fusion is 1", so ε is added to every term of the sum.

Other details:

- **Pyramid kernel (Eq. 13).** The paper gives a "5 × 5 Gaussian kernel" with no values. The 5-tap binomial filter [1 4 6 4 1] / 16 along both axes, the standard pyramid kernel, is used. Upsampling inserts zeros and smooths with gain 4. The coarsest Laplacian level keeps the Gaussian residual.
- **`value_range`.** The scale the measures are taken on: 1 for images in [0, 1], 255 for 8-bit values (the range Eq. 6 maps to). It matters because Eq. 8 adds 1 and Eq. 11 adds ε = 0.1 to these measures. The exposure weight always uses Y in [0, 1], where "well exposed" is 0.5.
- **Saliency blur.** `saliency_blur` (not in the paper) blurs the image first with a small Gaussian, as the authors' code and Achanta et al. do.
- **Brightness weight.** `brightness` (not in the paper) scales each input's weight map by its brightness mean(Y)² and normalises again (Wang et al. [33], in the authors' code).
- **Colour spaces.** The default config fuses in YCbCr as MATLAB defines it (the authors' code), with the same luma and chroma measures as YUV. RGB and Lab are the alternatives in the paper's ablation (Table IV). The paper gives no weight definitions for them, so RGB uses Mertens et al.'s measures and Lab (scaled by 1/100) uses the YUV ones.

## `color_spaces.py`

- **CIELab** is sRGB with the D65 white point. Values outside [0, 1] are converted rather than clipped: the luminance stage can leave a few, and clipping them first would shift their hue. Out-of-gamut colours come back outside [0, 1], and the caller decides whether to clip.
- **YUV** is BT.601.
- **YCbCr** is BT.601 with the studio-range offsets, as MATLAB's `rgb2ycbcr` gives for images in [0, 1]: Y in [16, 235] / 255, Cb and Cr in [16, 240] / 255, centred on 128 / 255.
- **Fusion spaces.** The paper says YUV; the authors' code fuses in MATLAB's YCbCr. RGB and Lab are the alternatives compared in the paper's ablation. `lab` divides CIELab by 100 so L is in [0, 1] like Y; `lab_raw` keeps L in [0, 100].

## `local_contrast.py`: MLLE's local contrast step (an extension, not in CDEF)

Zhang, Zhuang, Sun, Li, Kwong, Li, "Underwater Image Enhancement via Minimal Color Loss and Locally Adaptive Contrast Enhancement" (MLLE), IEEE TIP 31, 2022, Sec. III-C-1 (doi:10.1109/TIP.2022.3177129).

For the block B around each pixel, the local mean u_B and spread s_B come from the integral and squared integral maps (Eqs. 10–11; a box filter computes the same sums). The high-frequency part L − u_B is amplified by α = s_G / s_B, with s_G the spread of the whole image, and α is capped at β (Eqs. 12–13). A guided filter then removes amplified noise (Eq. 14).

Choices the paper leaves open:

- Eq. 11 defines the spread as the variance, so α is a ratio of variances (`spread="variance"`). `spread="std"` uses standard deviations, as most adaptive contrast enhancement does.
- Blocks are taken around every pixel (a sliding window), which is what the integral maps make cheap.
- Eq. 14's guide is the enhanced block normalised to [0, 1]. Normalisation is a linear map, so with the block itself as input the guided filter is the edge-preserving self-guided filter. The paper gives no radius or ε.
- L is used in [0, 1] (CIELab L / 100).

The authors' code (github.com/Li-Chongyi/MMLE_code, MIT; compiled MATLAB, run only as a black box to check these readings) matched the standard deviation better than the variance on every setting tried. Its final stage also balances a\* and b\* (Sec. III-C-2, Eq. 17). Run on 8 images, it shifted b\* towards zero by about the amount Eq. 17 gives when a\* and b\* are offset by 128 (8-bit CIELab), so `color_balance()` uses that offset. With signed a\* and b\*, the denominator of Eq. 17 can be near zero.

For comparison, `method="clahe"` replaces Eqs. 10–14 with contrast limited adaptive histogram equalization (Zuiderveld, "Contrast limited adaptive histogram equalization", Graphics Gems IV, 1994) of the same L channel. It uses scikit-image's implementation with its defaults, which are those of MATLAB's `adapthisteq`: an 8 × 8 grid of tiles, clip limit 0.01, 256 bins.

## `run_dataset.py`

Writes `outputs/<method>/<dataset>/<image name>.png`, the layout the scoring scripts in `metrics/` read. Images already saved are skipped, so a stopped run resumes where it left off. Each image is written under a temporary name first, so a stop never leaves a partial PNG.

`--sample` uses the fixed subset of every 15th UIEB image and every 3rd C60 image (60 and 20 images).

Images are run in groups by size, each with as many workers as fit in `--memory-gb`. The memory per megapixel depends on the luminance stage. The papers-only BIMEF solves its linear system exactly at full resolution (about 4.5 GB per megapixel). The default config's BIMEF solves at half size with an approximate solve (about 0.3 GB per megapixel measured, 0.5 reserved). ICSP reserves 1 GB.
