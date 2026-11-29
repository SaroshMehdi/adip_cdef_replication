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
