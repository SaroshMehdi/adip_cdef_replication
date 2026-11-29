# Paper groundwork: extending CDEF (target: IEEE Journal of Oceanic Engineering)

Status: groundwork, 2026-11-29. Full-dataset results of the proposed configuration
(`cdef_paper/extensions/icsp_mlle.yaml`) are in Sec. 4.

## 1. Target journal: IEEE JOE requirements

From the IEEE OES guide for authors (updated 7 April 2026,
https://ieeeoes.org/publication/ieee-joe/guide-for-authors-ieee-joe/):

- **Scope:** "novel research results" with "a significant component of new scientific or engineering
  analysis ... and quantitative validation". Analysis sections (Sec. 4 below) carry this, not only results.
- **Review format:** single column, double-spaced, 12 pt, page numbers and continuous line numbers
  (they must not restart on each page). IEEE LaTeX/Word template, modified to review format. No page limit.
- **Abstract:** 150-250 words, one paragraph, no abbreviations, references, equations or tables.
  3-5 keywords. A graphical abstract is optional.
- **References:** numbered in order of citation, IEEE style, **with a resolvable DOI for every source
  that has one** (Crossref lookup). Reviewers are often picked from the bibliography; citing work from
  a range of regions is encouraged.
- **AI disclosure:** per IEEE policy, any AI-generated content must be disclosed in the
  Acknowledgment section (editing/grammar use: disclosure recommended, not required).
- **Process:** single-blind review (reviewers know the authors), at least two reviewers, decision in
  about 3-4 months. ORCID required for every author. Submission: https://controls.papercept.net/journals/joe
- **Note:** CDEF itself is a JOE paper (Yuan et al., JOE 50(4), 2025, doi:10.1109/JOE.2025.3591405), so
  its authors are likely reviewers. Describe the reproduction and every deviation from it precisely.

## 2. Framing

An **extension of CDEF**, filling two gaps that CDEF leaves:

1. **Underwater-specific luminance compensation.** CDEF's LC is a "simple light enhancement method"
   (BIMEF [Ying et al. 2017], designed for low-light photos), and CDEF Sec. IV-B notes that "some modules
   in our framework directly adopt general methods. By refining and optimizing these specific modules,
   we can potentially enhance the performance". We replace it with the illumination step of ICSP
   (Hou et al., TCSVT 2024), designed for non-uniform underwater illumination.
2. **Locally adaptive contrast.** CDEF's tone maps (F1, F2) are global stretches; its local stages are
   contour sharpening (CBM, top-hat) and transmission-driven dehazing (IDE). No stage adapts its gain to
   local contrast statistics. We add MLLE's locally adaptive contrast enhancement (Zhang et al., TIP 2022,
   Eqs. 10-14) on the fused output, where MLLE applies it.

The two are complementary in their own papers' terms: MLLE's conclusion says it "still cannot handle the
underwater images acquired in low light conditions well", which is the case ICSP's illumination targets.

### Contributions (draft)

1. A faithful, documented reimplementation of CDEF, with every ambiguity in the paper resolved and
   stated (misprinted Eqs. 7, 10, 11; settings taken from the authors' code).
   - **Scoring:** on the raw images, our scores equal CDEF's published Raw row (four decimals for
     UCIQE, FDUM and CEIQ), so all of CDEF's published comparisons carry over.
   - **Enhancement:** URanker is within 1.6% of the published CDEF on all four sets.
   - **FDUM:** 2.5–9.2% higher than published. But the authors' own released code, run on a 141-image
     sample, is higher still on all four sets, so their table is not reproduced by their own code
     (`results_authors_code.md`).
   - **Against the authors' code** on the sample: our CDEF's URanker is −0.8% (n.s.), and the proposed
     method is +11.2%, higher on 92% of images.
2. An underwater-specific luminance compensation for CDEF from ICSP's illumination step, with an
   analysis of why the HSI-mean illumination of ICSP's Eq. 7 clips colour-cast images when used alone,
   and a brightest-channel estimate (LIME, Guo et al. TIP 2017, Eqs. 3-4) with the bound
   I_c * B^gamma / B^ <= 1.
3. An analysis of where local contrast can enter CDEF:
   - **Fusion weights.** CDEF's weights favour pixel-scale detail: CBM and IDE raise the contrast
     factor about 3x and 2x and together take 72% of the weight. A mid-scale local contrast step added
     as a fifth input raises it by only 20% and gets the weight of a tone-mapped input (13%).
   - **Before CBM/IDE.** Enhancing there is amplified into clipped highlights.
   - **On the output.** Highlights are kept.

   Supported by a weight analysis (141 images) and a position ablation (Sec. 5).
4. Evaluation on UIEB, C60, EUVP and UCCS (1,765 images) with five no-reference metrics, an ablation of
   each extension, per-image win rates and significance tests, and an artifact audit (blown highlights,
   colour shifts) reported as limitations.

## 3. Outline

| Section | Content | Evidence (existing / to make) |
|---|---|---|
| I. Introduction | Underwater degradation; fusion methods; CDEF; the two gaps; contributions | CDEF Sec. IV-B quote; MLLE limitation quote |
| II. Related work | A. Physics-based restoration; B. Non-physical enhancement and fusion; C. Illumination / Retinex (low-light and underwater); D. Local contrast enhancement; E. Learning-based UIE; F. No-reference underwater IQA | See Sec. 6 |
| III. CDEF overview and reproduction | Pipeline (LC, CC, F1-F4, fusion); ambiguities resolved; reproduction table vs paper | README.md, `results/scores`, Table "your CDEF vs paper" |
| IV. Proposed extensions | A. ICSP illumination as LC (Eqs. 7-9, 14, 16-17; L0 term inactive at omega <= 0; gamma); B. brightest-channel fix and bound; C. MLLE local contrast on the output | `luminance_icsp.py`, `local_contrast.py` docstrings; Fig: 909_img_ clipping |
| V. Analysis of the local-contrast position | Weight shares and the factors behind them (contrast, saliency); fifth-input test; base-only test (78%); position ablation table; highlight clipping | `docs/lc_position_justification.md`, `figures/lc_position_*.jpg`, `figures/f5_sample.jpg` |
| VI. Experiments | Settings; comparison with other methods (qualitative, quantitative); 2x2 ablation; sensitivity (gamma, beta, block); significance tests; runtime | `results_*.md`; visual comparison runs and runtime to do |
| VII. Limitations | Cyan water from the LC fix (20/1,765), and URanker rewarding it on C60 579; whitened EUVP sand (13 images); CDEF's own cyan/pink blotches | `results_audit.md`, `figures/final_audit_*.jpg` |
| VIII. Conclusion | | |

## 4. Experiments: status and results

All full-set numbers are on 1,765 images (UIEB 890, C60 60, EUVP 515, UCCS 300) and use
no-reference metrics only.

**Result files** (the scripts are in `scripts/`):

| File | Contents |
|---|---|
| `results_ablation.md` | 2x2 ablation; Wilcoxon signed-rank tests with Holm correction |
| `results_significance.csv` | All tests: median paired change, share improved, raw and adjusted p |
| `results_comparison.md` | CDEF's published Tables I-II plus our reproduction and the proposed method |
| `results_audit.md`, `audit_full.csv` | Artifact audit (blown, crushed, cyan, brightness) |
| `results_sensitivity.md`, `../../figures/sensitivity.png` | gamma, beta and window sweeps on the 141-image sample |
| `results_fusion_weights.md`, `fusion_weights.csv` | Fusion-weight shares and weight factors per input, 141-image sample |
| `results_reproduction.md` | Raw scores match CDEF's published Raw row (scoring identical); our CDEF vs published; the FDUM check |
| `results_authors_code.md` | The authors' CDEF code on the 141-image sample vs ours and the proposed method |
| `results_cdef_ablation.md` | CDEF's Table IV (UIEB) published vs our runs; LC fix vs no LC |
| `results_gamma.md` | What gamma 0.6 rests on (ICSP's two sample outputs imply about 0.37 and 0.8) |
| `results_runtime.md` | Seconds per image, your CDEF vs proposed, Ryzen 5 5600X, 1 thread |
| `results_clahe.md` | CLAHE vs MLLE's step at the output, 371-image sample, with noise and clipping |

**Headline results (proposed vs your CDEF, URanker):**

| Set | URanker | Images improved |
|---|---|---|
| UIEB | +11.3% | 95% |
| C60 | +20.4% | 98% |
| EUVP | +7.2% | 87% |
| UCCS | +11.2% | 100% |

- These URanker gains are significant (Holm-adjusted p < 0.01) on all four sets.
- CEIQ rises on every set and CCF on three (C60 n.s.); UCIQE falls slightly (−0.1% to −1.1%).
- Against the published methods in CDEF's tables, the proposed method ranks first on URanker and CEIQ on all
  four sets, first on CCF on EUVP and UCCS, and second on UCIQE on three sets. FDUM is led by UNTV on three sets (the proposed method leads on C60);
  CDEF names UNTV as a case where the metrics disagree with visual quality and argues (Fig. 8) that
  "mis-vivid colors improve the values of UCIQE and FDUM".

**Evidence for gap 1** (`results_cdef_ablation.md`, UIEB, paired against "w/o LC"):
- BIMEF (your CDEF) raises URanker by only 2.6% over no luminance compensation, and helps on 63% of
  images.
- The LC fix raises it by 5.8% and helps on 83% (p < 1e-90).

This is the quantitative form of CDEF's own remark that a general module could be improved.

**CDEF's Table IV is not reproduced row by row.** The full model matches, but "w/o IDE" and the
"MEF" rows score 7–17% higher in URanker than published, and "w/o TM" scores 11% lower. CDEF does not
say how each module was removed. Do not present a Table IV reproduction; use our own 2x2 ablation.

**Each extension adds to the other:**
- The proposed method beats the LC fix alone on URanker on 89–100% of images.
- It beats local contrast alone on 69–80% (all p < 0.01).

| Item | Status |
|---|---|
| CDEF reproduction, full sets | done |
| LC fix alone, full | done (URanker +2.5% to +6.3%; significant on all sets) |
| Local contrast on output alone, full | done (URanker +5.0% to +13.9%) |
| LC fix + local contrast on output (proposed), full | done (table above) |
| 2x2 ablation + significance | done (`results_ablation.md`) |
| Artifact audit, proposed method | done (`results_audit.md`): mean blown 2.19% vs your CDEF's 2.28%; 13 EUVP images with 5 or more points more blown; about 20 images with cyan water from the LC fix |
| Position ablation (F1/F2, base only, F5, output), sample | done; F1/F2 also full |
| Comparison with other methods | published numbers tabulated (`results_comparison.md`). Comparability confirmed: our raw-image scores equal CDEF's published Raw row (`results_reproduction.md`). To do (user): run some of the methods for the visual comparison figure |
| Sensitivity: gamma, beta, window | done on the sample (`results_sensitivity.md`); values kept fixed |
| CLAHE at the output position | **not in the paper (user decision, 2026-11-29); kept for the review response.** Done on a 371-image sample (`results_clahe.md`): CLAHE scores higher on all five metrics but amplifies JPEG blocks and noise in flat water. Do not write that MLLE's step is better than other local contrast methods |
| Runtime | done (`results_runtime.md`): proposed 5–10% slower than your CDEF on UIEB/C60, slightly faster on EUVP/UCCS |
| Downstream task (keypoint matching, as Ancuti 2018 and MLLE do) | optional |

## 4c. Before writing: what is still open (2026-11-29)

| Item | Who | Notes |
|---|---|---|
| Visual comparison with other methods | partly done | Nine MATLAB methods (8 of CDEF's traditional ones + ICSP) run on 20 figure images: `figures/comparison_<dataset>.jpg`, `comparison_methods.md`. Still to do: the six learning methods (weights needed) and choosing which rows go in the paper. PCFB has no public code |
| Full text of WFAC, PBPE, Hu et al. 2024, VCU-Net, ICIP 2022 limits paper | user | Only abstracts read. Get them through the university login or put the PDFs in `docs/`. WFAC matters most |
| Paper figures | | Draft pipeline (`figures/pipeline.pdf`). Still to make clean versions of: LC fix clipping (909_img_, mean vs brightest channel), position analysis, comparison, failure cases (`figures/final_audit_*`) |
| JOE logistics | user | Author list, ORCID for each author, AI-use disclosure, code/data availability statement |
| Downstream test (keypoint matching) | optional | Would support JOE's "engineering analysis" |
| Clean-up of unused outputs | ask | `outputs/ext_mlle_output` (variance, outdated), CLAHE folders, `results/scores/ext_clahe_output_UIEB/` (partial) |

## 4b. Datasets (as used; counted 2026-11-29)

| Set | Folder | Images | Format | Size (H x W) | Notes |
|---|---|---|---|---|---|
| UIEB | `data/UIEB/raw` | 890 | PNG | 159-1450 x 225-2180 (median 480 x 664; 289 distinct sizes) | Li et al. TIP 2020; references not used (no full-reference metrics) |
| C60 | `data/UIEB/challenging` | 60 | PNG | 194-1124 x 259-2000 (median 720 x 1280) | UIEB's challenging set, no references |
| EUVP | `data/EUVP/test_samples/Inp` | 515 | JPEG | 256 x 256 | Islam et al. RA-L 2020, test samples; confirmed as CDEF's set by its raw scores (`data/README.md`); Kaggle mirror, CC0 |
| UCCS | `data/UCCS` | 300 | JPEG | 300 x 400 | Liu et al. TCSVT 2020 (RUIE); 100 each blue, green, blue-green |

All images are processed at their original resolution, as in CDEF.

## 5. Questions reviewers are likely to ask

- *Why no PSNR/SSIM?* CDEF uses no-reference metrics only, "due to the challenging nature of the
  underwater environment, it is difficult to obtain reference images" (CDEF Sec. IV-A); UIEB's references
  were selected from enhanced outputs, not captured. Cite both.
- *Is URanker being gamed?* No parameter was tuned on it: every value is from a paper, the authors' code,
  or a stated metric-free rule; the position was chosen against the higher URanker; an artifact audit is
  reported.
- *Why gamma 0.6?* Not in ICSP, and **not** a match to ICSP's outputs: its two sample images imply
  gamma of about 0.37 and 0.8 (`results_gamma.md`). Present it as a free parameter inside that range and show
  the sweep (`results_sensitivity.md`): URanker is flat from 0.2 to 0.8, and 0.6 keeps CDEF's brightness.
- *Why MLLE's local contrast and not CLAHE?* Not raised in the paper. If a reviewer asks: `results_clahe.md`
  and the crops (`figures/clahe_vs_mlle*`). CLAHE wins on every no-reference metric; the answer is the visible
  block/noise amplification in flat water, which MLLE's guided filter (Eq. 14) suppresses.
- *Do the gains come from brightening?* No: the median change in mean L* is +0.4 and the mean blown
  share falls (2.19% vs 2.28%), see `results_audit.md`.
- *Is the gain from one extension only?* The 2x2 ablation and the paired tests of the proposed method
  against each single extension answer this.
- *Is "ICSP" the whole method?* No: only its illumination step, with LIME's channel choice. Say so
  wherever ICSP is cited.

## 6. Related-work map (sources in hand, from CDEF's bibliography and docs/)

DOI marked "verify" = to confirm with Crossref.

| Group | Work | Role in our paper | DOI |
|---|---|---|---|
| Base | Yuan et al., CDEF, JOE 2025 | method extended | 10.1109/JOE.2025.3591405 |
| Fusion | Ancuti et al., Color balance and fusion, TIP 2018 | fusion inputs; summed weights (contrast to CDEF's product) | 10.1109/TIP.2017.2759252 |
| Fusion | Mertens et al., Exposure fusion, PG 2007 | product weights, pyramids | verify |
| Fusion | Wang et al., Detail-enhanced MEF in YUV, TCSVT 2020 | CDEF's YUV weights, brightness term | verify |
| Fusion | Kou et al., GGIF pyramid MEF, ICME 2017 | fusion background | verify |
| CDEF inputs | Yuan et al., CBM, TGRS 2021 | F3 | 10.1109/TGRS.2020.3033407 |
| CDEF inputs | Ju et al., IDE, TIP 2021 | F4 | 10.1109/TIP.2021.3050643 |
| Illumination | Ying et al., BIMEF, arXiv 2017 | CDEF's LC (replaced) | arXiv:1711.00591 |
| Illumination | Guo et al., LIME, TIP 2017 | brightest-channel estimate | 10.1109/TIP.2016.2639450 |
| Illumination | Hou et al., ICSP, TCSVT 2024 | our LC | 10.1109/TCSVT.2023.3290363 |
| Local contrast | Zhang et al., MLLE, TIP 2022 | our local contrast | 10.1109/TIP.2022.3177129 |
| Physics | Song et al., ULAP, PCM 2018 | restoration background | 10.1007/978-3-030-00776-8_62 |
| Physics | Zhou et al., MCLA, JOE 2023 | comparison | verify |
| Physics/var. | Xie et al., UNTV, TCSVT 2022 | comparison | verify |
| Enhancement | Zhuang et al., BRUIE, EAAI 2021; Yuan et al., TEBCF, TGRS 2022; An et al., HFM, EAAI 2024; Zhang et al., WWPF, TCSVT 2024; Zhang et al., PCFB, TCSVT 2024 | comparison | verify |
| Learning | Li et al., Ucolor, TIP 2021; Fu et al., PUIE-Net, ECCV 2022; Guo et al., NU2Net/URanker, AAAI 2023; Cong et al., PUGAN, TIP 2023; Huang et al., Semi-UIR, CVPR 2023; Zhou et al., HCLR-Net, IJCV 2024 | comparison | verify |
| Datasets | Li et al., UIEB, TIP 2020; Islam et al., EUVP (FUnIE-GAN), RA-L 2020; Liu et al., RUIE/UCCS, TCSVT 2020 | benchmarks | verify |
| Metrics | Yang & Sowmya, UCIQE, TIP 2015; Yang et al., FDUM, SPIC 2021; Yan et al., CEIQ, arXiv 2019; Wang et al., CCF, CEE 2018; Guo et al., URanker, AAAI 2023 | evaluation | verify |
| IQA caveat | Wang et al., domain adaptation for UIE, TIP 2023 | limits of fixed-weight metrics | verify |

All DOIs above are now verified; see `references.bib` (43 entries) and `related_work_notes.md`, which adds
WFAC (closest prior work for the local-contrast extension), PBPE, Hu et al. 2024, VCU-Net, the ICIP 2022
limits paper and the TETCI 2026 survey.
