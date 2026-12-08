# Analysis scripts for the paper

Run from the project root, after `run_dataset` and the metric scoring have produced `outputs/` and `results/scores/`.

| Script | Writes |
|---|---|
| `paper_stats.py` | `docs/paper/results_ablation.md` (2x2 ablation), `docs/paper/results_significance.csv` (Wilcoxon, Holm) |
| `comparison_table.py` | `docs/paper/results_comparison.md` (CDEF's published Tables I-II plus our rows) |
| `audit_full.py` | `docs/paper/audit_full.csv` (per-image brightness, blown, crushed, cyan, saturation) |
| `audit_figs.py` | `figures/final_audit_*.jpg` |
| `sensitivity.py` | `docs/paper/results_sensitivity.md`, `figures/sensitivity.png` (141-image sample) |
| `post_local_contrast.py` | applies an output-position local contrast config to saved outputs (CLAHE versions) |
| `clahe_stats.py` | `docs/paper/results_clahe.md` (tables and tests; keeps the hand-written notes from "## Artifacts" on) |
| `clahe_figs.py` | `figures/clahe_vs_mlle.jpg` |
| `fusion_weights.py` | `docs/paper/results_fusion_weights.md`, `fusion_weights.csv` |
| `cdef_ablation_table.py` | `docs/paper/results_cdef_ablation.md` |
| `pipeline_figure.py` | `figures/pipeline.pdf`, `figures/pipeline.png` (draft) |
| `comparison_figs.py` | `figures/comparison_<dataset>.jpg` (after `comparison/run_methods.m` in MATLAB) |
| `run_sample_nomask.py`, `nomask_stats.py` | Sample runs with Eq. 2's mask off (the authors' code behaviour) and `docs/paper/results_nomask.md` |
| `authors_sample_stats.py` | `docs/paper/results_authors_code.md` (after `comparison/run_methods.m` with `cdef_authors` on `sample_141.csv`) |

## Details

What each script measures and how, moved here from the scripts' own headers.

### Samples

- **141-image sample** (`comparison/sample_141.csv`): every 15th UIEB image, every 3rd C60, every 17th EUVP and every 10th UCCS, sorted by path.
- **371-image CLAHE sample**: every 5th image of UIEB, EUVP and UCCS and every 2nd of C60, sorted by path.

### Statistics

- **`paper_stats.py`**: on the full datasets (1,765 images), no-reference metrics only.
  1. The 2x2 ablation: your CDEF, + LC fix, + local contrast on the output, and both. Means and % change against your CDEF.
  2. Paired Wilcoxon signed-rank tests against your CDEF, per dataset and metric (two-sided), with Holm correction over all tests of a method. Also the share of images improved and the median paired change.
  3. The same for the final method against each single extension (does combining them help?). For CLAHE, see `clahe_stats.py`.
- **`clahe_stats.py`**: MLLE's local contrast step against CLAHE, both on L\* of the fused output, on the 371-image sample. The sample is scored as the methods `ext_clahe_output_s371` and `ext_icsp_clahe_s371`; the other versions are their full-set scores restricted to the same images. Paired Wilcoxon signed-rank tests (two-sided) over the pooled sample, Holm-corrected over the metrics of each comparison.
- **`sensitivity.py`**: one parameter (γ of the LC fix, β or the window of local contrast) is varied at a time, and the others stay at the proposed values (γ 0.6, β 2, window 25). The proposed values come from the authors' outputs (γ) and from MLLE (β, window), so this is a robustness check and no value is picked from it. Every score is the mean over the same 141 images. "Blown" is the share of pixels with all channels ≥ 250.
- **`nomask_stats.py`**: Eq. 2's mask on (`config.yaml`, as printed) against off (as the authors' code computes it), on the 141-image sample, for your CDEF and the proposed method. Mean scores with the mask on (full-set scores restricted to the sample) and off, the change, and paired Wilcoxon tests. Also a rough estimate of where the full-set gap to the published CDEF would move (the full-set gap plus the relative change on the sample), the pale cyan-white share (G, B > 0.97, R < 0.85) and blown pixels.
- **`run_sample_nomask.py`**: the mask-off run itself. M = 1 everywhere, which is what the authors' released code computes (`lib/color_correct_3C.m`; see `results_reproduction.md` Sec. 5). The main code is unchanged: the mask function is replaced at import, so every worker process gets the same patch. As a small run it uses every core at normal priority by default.
- **`fusion_weights.py`**: for each image of the 141-image sample, the share of the fusion weight each input gets (the mean of its normalised weight map, as used in Eq. 14). The same again with a fifth input, F5 = MLLE local contrast of the base image (F1 if greenish, else F2; settings of `mlle_output.yaml`). For the base and F5, the four factors of the weight product (contrast, saturation, saliency, exposure; CDEF Eqs. 7–11) are averaged over the image, to show which factor decides F5's weight. Also the mean |change| of the output when F5 is added. The main code is unchanged.
- **`audit_full.py`**: for the 2x2 versions (plus the F1/F2 combination for comparison), per image and method: mean L\*, 99th-percentile L\*, blown (all channels ≥ 250), crushed (max channel ≤ 3), vivid cyan (OpenCV hue 80–100, S > 0.6, V > 0.7) and mean HSV saturation.
- **`post_local_contrast.py`**: with `local_contrast.at: output` the step is the last one, so applying it to the saved output of the config without it gives the same image up to 8-bit rounding. Checked against the pipeline with MLLE's step (`ext_icsp_max06` + local contrast against `ext_icsp_max06_lcout`, 12 random images): a maximum difference of 4/255, and fewer than 0.02% of pixels differ by more than 1/255.
- **`rank_difference.py`**: `lightness` (the default) is the mean absolute difference of CIELab L\* (0–100), which is what the two extensions change (relighting and local contrast) and which ignores hue. `deltaE` is the mean CIELab colour difference (ΔE 1976). `<cdef_folder>` is an `outputs/` folder: our CDEF to screen a whole set, or the authors' code on a short list. It prints the n largest.

### Checks not in the paper

- **`visible_edges.py`**: blind contrast enhancement assessment by gradient ratioing at visible edges (Hautière, Tarel, Aubert, Dumont, *Image Anal. Stereol.* 27(2):87–95, 2008, doi:10.5566/ias.v27.p87-95).
  - Visible edges (Eqs. 18–23): Köhler's segmentation applied locally, in non-overlapping B × B blocks of the grey image. B is not given in the paper, which refers to earlier work; B = 8 here. In a block, a pair of 4-neighbours (x, y) is separated by a threshold s if min(f(x), f(y)) ≤ s < max(f(x), f(y)) (Eq. 20). Its contrast is min(|s − f(x)| / max(s, f(x)), |s − f(y)| / max(s, f(y))) (Eq. 21). C(s) is the mean over the separated pairs (Eq. 22), and s0 = argmax C(s) (Eq. 23). If 2 C(s0) > 5%, the pixels of the pairs separated by s0 are visible edges.
  - Descriptors of the restored image Ir against the original Io (Eqs. 24–26): e = (n_r − n_o) / n_o, the rate of new visible edges; r̄ = exp(mean over the visible edges of Ir of log(|∇Ir| / |∇Io|)), with Sobel gradients, skipping pixels with a zero gradient in either image; σ = the share of pixels black (0) or white (255) in Ir but not in Io.
- **`visible_edge_stats.py`**: an image counts as "improved" if it has more visible edges (e > 0), stronger gradients at visible edges (r̄ > 1) and no more saturated (black or white) pixels than CDEF. `list.csv` holds `dataset,path` lines (e.g. `comparison/sample_141.csv`); `all` means every image of the four sets. It prints a summary per variant and set.
- **`dark_regions.py`**: gap 1. The darkest part of each raw image is where weak or uneven light hides detail, so each method is measured there only. The dark region M is the pixels whose raw grey value is at or below the image's 20th percentile, fixed before any method runs. In M, for each method's output: mean L\* (CIELab, 0–100), visible-edge density (the share of pixels on visible edges, from `visible_edges.py`), mean Sobel gradient of the grey image, entropy of L\* (bits, 64 bins) and crushed blacks (share with grey ≤ 5). It prints the means and the share of images above CDEF.
- **`feature_matching.py`**: for each raw image, a second view is made by a known similarity transform (rotation 10°, scale 0.9, about the image centre). Both views are enhanced separately by each method (our CDEF, the proposed method), and SIFT keypoints are matched between the two enhanced views (Lowe's ratio test, 0.75). A match is correct if the known transform maps its first keypoint within 3 px of its second. Keypoints near the border of the rotated view are ignored. It reports the number of correct matches and the share of matches that are correct (precision).

### Figures

- **`comparison_figs.py`**: rows are the figure images of one dataset; columns are raw, the other methods run with their authors' code (`outputs/cmp_*`, CDEF included) and the proposed method. Every tile is centre-cropped to 4:3 so the grid lines up. Method names head the columns and image names label the rows. Images come from `comparison/figure_images.csv`, except UIEB (the paper's Fig. 3), which uses `comparison/fig3_images.csv`: the five images whose output differs most from the authors' CDEF in lightness (`rank_difference.py`, `results/difference_lightness_fig3_cdef_authors_UIEB.csv`).
- **`where_it_differs.py`**: one image per dataset (`comparison/difference_images.csv`). In each set, the image whose proposed output differs most from the authors' CDEF in mean |ΔL\*| (`rank_difference.py`; screened with our CDEF, then the top 10 per set rerun with the authors' code). For UIEB it is the highest-ranked image not already in Fig. 3. The earlier, hand-picked list is `comparison/difference_images_byeye.csv`. Tiles are centre-cropped to 4:3.
- **`failure_figure.py`**: images from `comparison/failure_images.csv`, chosen by the rise in vivid-cyan pixels against the authors' CDEF output (EUVP test_p592 +24.4 points, UIEB 323 +22.9; C60 579 is already in Fig. 4), the largest rise in blown pixels (EUVP test_p98, `audit_full.csv`), and UIEB 479, the colour-patch example in the text. Tiles are centre-cropped to 4:3.
- **`clahe_figs.py`**: columns are + LC fix (no local contrast), + LC fix + MLLE step (proposed), and + LC fix + CLAHE, with 4x crops of the flattest region of the raw image. Images are a fixed random draw from the 371-image CLAHE sample.
- **`method_difference_figure.py`**: the top row is the authors' code, every stage saved by `comparison/cdef_authors_stages.m` (its output equals the official run). The bottom row is the proposed method (`cdef_paper/extensions/icsp_mlle.yaml`). The two changed stages are orange.
- **`pipeline_figure.py`**: C60 image 616 run through the proposed method: raw, the illumination map and the relit image (extension 1), colour compensation, the four fusion inputs with their fusion-weight maps, the fused image and the output after local contrast (extension 2). Connectors are right-angled and run along shared bus lines.

### Draft

- **`make_twocolumn.py`**: generated from `docs/paper/draft/main.tex` so the two never drift apart; the review copy (`main.tex`, `main.pdf`) is not changed. It switches to the IEEEtran journal class at 10 pt in two columns, with no double spacing or line numbers. Wide figures and tables (the pipeline, the sensitivity plot, and every table scaled to the line width) span both columns. Compile it in the draft folder (pdflatex, bibtex, pdflatex twice).
