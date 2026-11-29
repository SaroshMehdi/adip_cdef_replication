# Related work: notes for Sec. II

Every DOI below was checked on Crossref (2026-11-29); BibTeX keys refer to `references.bib`.
Abstract-level reading only where marked "(abstract)": read the full paper before relying on details.

## A. CDEF and the modules it builds on (read in full, in `docs/`)

- **CDEF** (Yuan, Zhang, Cai, JOE 50(4), 2025, `yuan2025cdef`). Bluish/greenish discrimination, luminance
  compensation (BIMEF), colour compensation, four fusion inputs (two global stretches, CBM, IDE), multiscale
  exposure fusion in YUV with product weights. Evaluates with no-reference metrics only (UCIQE, FDUM,
  CEIQ, CCF, URanker) on EUVP, UIEB, C60, UCCS. Sec. IV-B: "some modules in our framework directly adopt
  general methods". Its own Fig. 8 argues that UCIQE/FDUM reward over-enhancement and that URanker is
  closer to human judgement. Its Tables I-II (15 methods, transcribed in `cdef_published_tables.csv`) are
  the comparison baseline.
- **BIMEF** (Ying et al., arXiv 2017, `ying2017bimef`): CDEF's LC; a low-light method.
- **CBM** (Yuan et al., TGRS 2021, `yuan2021cbm`): top-hat contour sharpening; F3.
- **IDE** (Ju et al., TIP 2021, `ju2021ide`): dehazing with an enhanced scattering model; F4.
- **Exposure fusion** (Mertens et al., PG 2007, `mertens2007exposure`): product of quality measures,
  Laplacian/Gaussian pyramids. **YUV MEF** (Wang et al., TCSVT 2020, `wang2020detail`): CDEF's weights and
  brightness term. **GGIF pyramid** (Kou et al., ICME 2017, `kou2017multiscale`).

## B. Fusion-based underwater enhancement

- **Ancuti et al.** (CVPR 2012, `ancuti2012fusion`; TIP 2018, `ancuti2018color`): two inputs from a
  white-balanced image, gamma-corrected and sharpened; weights (Laplacian contrast, saliency, saturation)
  are **summed** per input (CDEF multiplies them; we did not test whether this changes the outcome).
- **WFAC** (Zhang et al., TCSVT 2025, doi:10.1109/TCSVT.2025.3545595) (abstract): fuses a globally and a
  **locally** contrast-enhanced image, the local one from local mean and variance ("rapid integration
  statistical strategy", i.e. MLLE-style), with wavelet decomposition fusion. **Closest prior work to our
  local-contrast extension; must be cited and distinguished**: WFAC builds the fusion around the contrast
  inputs, while we show that in CDEF's fusion, whose weights favour pixel-scale detail, a mid-scale local-contrast input gets
  little weight, and add the step after the fusion instead.
- **Complementary advantage fusion of global and local contrast** (Zhou et al., Comput. Electr. Eng. 2023, `zhou2023complementary`,
  doi:10.1016/j.compeleceng.2023.108990): earlier version of the same idea (no abstract retrieved).
- **PBPE** (Liang et al., JOE 2025, doi:10.1109/JOE.2025.3555684) (abstract): piecewise colour balancing,
  transmission-guided detail pyramid. A recent JOE fusion/pyramid method.
- **Colour-cast correction and luminance fusion** (Hu et al., JOE 49(1), 2024, doi:10.1109/JOE.2023.3306591)
  (abstract): colour-cast classification (like CDEF's bluish/greenish split), HE plus multiscale detail on
  luminance. A recent JOE method in the same family.
- Methods in CDEF's comparison: TEBCF (`yuan2022tebcf`), HFM (`an2024hfm`), WWPF (`zhang2024wwpf`),
  PCFB (`zhang2024pcfb`).

## C. Illumination and Retinex (the LC gap)

- **LIME** (Guo, Li, Ling, TIP 2017, `guo2017lime`) (read in full): brightest-channel initial illumination
  (Eq. 2), "guarantees that the recovery will not be saturated" (leading into Eq. 3); designed for low-light photos.
- **ICSP** (Hou et al., TCSVT 2024, `hou2024icsp`) (read in full): illumination channel sparsity prior
  for non-uniform illumination underwater images; variational Retinex with L0, constraint and gradient
  terms; NUID dataset (925 images). We use its illumination step only.
- **BRUIE** (Zhuang et al., EAAI 2021, `zhuang2021bruie`): Bayesian Retinex for underwater images.
- **VCU-Net** (Mi et al., JOE 2025, doi:10.1109/JOE.2024.3463840) (abstract): artificial light on AUVs
  produces a footprint and biased veiling light that "existing UIE methods do not take into account".
  Supports the case for an underwater-specific illumination step; learning-based.
- Open item: recent non-learning work on non-uniform/artificial illumination underwater beyond ICSP.

## D. Local contrast

- **MLLE** (Zhang et al., TIP 2022, `zhang2022mlle`) (read in full): local mean/variance via integral
  maps, gain capped at beta, guided-filter refinement, as its final stage. Conclusion: "still cannot handle
  the underwater images acquired in low light conditions well" (complementary to ICSP's illumination).
- WFAC (above) uses the same kind of local statistics as a fusion input.
- **CLAHE** (Zuiderveld, Graphics Gems IV, 1994, `zuiderveld1994clahe`) is the standard alternative;
  used for underwater images by Hitam et al. (ICCAT 2013, `hitam2013mclahe`; not read yet, check its details before citing them).
  Our ablation applies it at the same position and on the same channel (L*), with the scikit-image /
  MATLAB adapthisteq defaults (8 x 8 tiles, clip limit 0.01).

## E. Physics-based restoration

- ULAP (Song et al., PCM 2018, `song2018ulap`), UNTV (Xie et al., TCSVT 2022, `xie2022untv`),
  MCLA (Zhou et al., JOE 2023, `zhou2023mcla`), dark channel prior (He et al., TPAMI 2011, `he2011dark`).

## F. Learning-based (comparison only)

Ucolor (`li2021ucolor`), PUIE-Net (`fu2022puie`), NU2Net/URanker (`guo2023uranker`), PUGAN
(`cong2023pugan`), Semi-UIR (`huang2023semiuir`), HCLR-Net (`zhou2024hclr`); survey: Cong et al.,
"A comprehensive survey on underwater image enhancement based on deep learning", IEEE TETCI 2026,
doi:10.1109/TETCI.2026.3668671.

## G. Evaluation and its limits

- Metrics: UCIQE (`yang2015uciqe`), FDUM (`yang2021fdum`), CEIQ (`yan2019ceiq`), CCF (`wang2018ccf`),
  URanker (`guo2023uranker`).
- **"On the limits of perceptual quality measures for enhanced underwater images"** (ICIP 2022,
  doi:10.1109/ICIP46576.2022.9897840, arXiv:2207.05470) (abstract): "none of the no-reference quality
  measures satisfactorily rates the quality of enhanced underwater images" (UIQM, UCIQE, CCF).
  **Cite honestly**: it is why we pair the metrics with an artifact audit and per-image visual checks, and
  why URanker (learned from human rankings) is the main metric.
- Domain adaptation for UIE (Wang et al., TIP 2023, `wang2023domain`): fixed-weight metrics vs diverse
  scenes (cited by CDEF for the same point).
- Datasets: UIEB (`li2020uieb`; references chosen from enhanced outputs, not captured), EUVP
  (`islam2020euvp`), RUIE/UCCS (`liu2020ruie`).

All entries above are in `references.bib` (45 entries).
