# Code for the methods in the visual comparison

These are the 15 methods in CDEF's Tables I–II, plus ICSP. Each repository was checked through the
GitHub API on 2026-11-29 for its language, top-level files, license and last push. Nothing has been
downloaded yet.

Our scores are directly comparable to CDEF's published ones (`results_reproduction.md`), so these runs
are only needed for **output images** in the visual comparison figure, not for the tables.

## Traditional methods

| Method | Paper | Repository | Code | Notes |
|---|---|---|---|---|
| Fusion | Ancuti et al., TIP 2018 | [bilityniu/underimage-fusion-enhancement](https://github.com/bilityniu/underimage-fusion-enhancement) | MATLAB source | No official code from Ancuti et al.; this reimplementation is by J. Yuan (CDEF's first author), so probably what CDEF ran. No license |
| BRUIE | Zhuang et al., EAAI 2021 | [zhuangpeixian/Bayesian-Retinex-Underwater-Enhancement](https://github.com/zhuangpeixian/Bayesian-Retinex-Underwater-Enhancement) | MATLAB, compiled `.p` + demo `.m` | Official (first author). Runs in MATLAB; source not readable |
| UNTV | Xie et al., TCSVT 2022 | [Hou-Guojia/UNTV](https://github.com/Hou-Guojia/UNTV) | MATLAB (`UNTV-Code/`) | Official (co-author G. Hou) |
| TEBCF | Yuan et al., TGRS 2021 | [bilityniu/TEBCF_tgrs](https://github.com/bilityniu/TEBCF_tgrs) | MATLAB | Official (CDEF's first author) |
| MLLE | Zhang et al., TIP 2022 | [Li-Chongyi/MMLE_code](https://github.com/Li-Chongyi/MMLE_code) | MATLAB, compiled | Official, MIT. Already used as a black box to check our MLLE step |
| MCLA | Zhou et al., JOE 2023 | [zhoujingchun03/MCLA_code](https://github.com/zhoujingchun03/MCLA_code) | MATLAB, compiled `.p` + `demo.m` | Official, MIT |
| HFM | An et al., EAAI 2024 | [An-Shunmin/HFM](https://github.com/An-Shunmin/HFM) | MATLAB (`main.m`, `functions/`) | Official. Its README also links all of the paper's result images (Google Drive) |
| WWPF | Zhang et al., TCSVT 2024 | [Li-Chongyi/WWPF_code](https://github.com/Li-Chongyi/WWPF_code) | `2023-WWPE.zip` | Official (in co-author C. Li's account). Contents not checked |
| PCFB | Zhang et al., TCSVT 2024 | **no GitHub repository found** | - | A web search points to a ResearchGate entry (publication 381259520, "2024-PCFB"). Needs a ResearchGate login, or ask the authors |

## Learning-based methods (pretrained weights needed)

| Method | Paper | Repository | Code | Weights |
|---|---|---|---|---|
| Ucolor | Li et al., TIP 2021 | [Li-Chongyi/Ucolor](https://github.com/Li-Chongyi/Ucolor) | TensorFlow (README only in the repo; code via its links) | Google Drive / Baidu links in the README |
| PUIE-Net | Fu et al., ECCV 2022 | [zhenqifu/PUIE-Net](https://github.com/zhenqifu/PUIE-Net) | PyTorch (`Test_MC.py`, `Test_MP.py`) | Google Drive links in the README |
| NU2Net | Guo et al., AAAI 2023 | [RQ-Wu/UnderwaterRanker](https://github.com/RQ-Wu/UnderwaterRanker) | PyTorch (`uie_demo.py`) | Same repository as URanker, already in `metrics/third_party/` |
| PUGAN | Cong et al., TIP 2023 | [rmcong/PUGAN_TIP2023](https://github.com/rmcong/PUGAN_TIP2023) | PyTorch (`test.py`) | Baidu links only (`pwd=mvpP`) |
| Semi-UIR | Huang et al., CVPR 2023 | [Huang-ShiRui/Semi-UIR](https://github.com/Huang-ShiRui/Semi-UIR) | PyTorch | A `pretrained/` folder in the repo |
| HCLR-Net | Zhou et al., IJCV 2024 | [zhoujingchun03/HCLR-Net](https://github.com/zhoujingchun03/HCLR-Net) | PyTorch, in `HCLR-Net.zip` | Baidu link in the README |

## Also worth adding

| Method | Repository | Code | Notes |
|---|---|---|---|
| ICSP (Hou et al., TCSVT 2024) | [Hou-Guojia/ICSP](https://github.com/Hou-Guojia/ICSP) | MATLAB, compiled `ICSP.p` + `main.m` | Official. Our LC fix uses its illumination step, so a reader will want the full ICSP beside it. Non-commercial use only (its README) |
| CDEF (Yuan et al., JOE 2025) | [bilityniu/CDEF](https://github.com/bilityniu/CDEF) | MATLAB, Apache-2.0 | The authors' code (already used as a guide). It does not ship the comparison methods' results |

## Practical notes

- **Can run with what is installed (MATLAB R2026b):** the eight MATLAB methods, ICSP and CDEF. MATLAB
  runs compiled `.p` files but cannot show their source; say so in the paper if they are used.
- **Need extra setup:**
  - The learning methods need their weights. Several are on Baidu, which may need an account.
  - Ucolor needs a TensorFlow 1.x environment.
  - PUIE-Net, NU2Net, PUGAN, Semi-UIR and HCLR-Net are PyTorch.
- **No repositories carry a license except** MLLE, MCLA (both MIT) and CDEF (Apache-2.0). Running them
  for a comparison figure is normal research use. Do not redistribute their code or weights.
- **A figure only needs a few images.** Four to six raw images per dataset is typical, so each method
  only has to run on about 20 images, not 1,765.

## Run status (2026-11-29): MATLAB methods done

All nine MATLAB methods (Fusion, BRUIE, UNTV, TEBCF, MLLE, MCLA, HFM, WWPF, ICSP) ran on the 20
figure images, five per dataset (`comparison/figure_images.csv`, random draw with seed 2026), with no
errors. Outputs are in `outputs/cmp_<method>/<dataset>/`. The comparison sheets, with your CDEF and the
proposed method alongside, are `figures/comparison_<dataset>.jpg` (`scripts/comparison_figs.py`).

**How the methods were run** (`comparison/run_methods.m`):
- The code was cloned into `comparison/repos/` (git-ignored) and is unchanged.
- Each method is called the way its own demo script calls it, with its default settings.
- Each repository is on the MATLAB path only while its own method runs, because several share function
  names (`boxfilter`, `guidedfilter`, ...).
- **Fusion:** `comparison/fusion_ancuti.m` repeats the repository's `main.m` without its figures and
  metrics.
- **MCLA:** it calls `sigmf` from the Fuzzy Logic Toolbox, which is not installed.
  `comparison/shims/sigmf.m` gives the same function from MATLAB's documented formula,
  1 / (1 + exp(-a (x - c))).
- **HFM:** runs from its own folder, as its `main.m` does, because it adds a subfolder by relative path.
- **Check:** on ICSP's two sample images, the driver reproduces the results shipped in the repository
  exactly (difference 0). So ICSP's strong cyan and yellow shifts on our images are how ICSP behaves,
  not a calling error.
- **Fixed bug:** one Fusion output (C60 image 5) was first saved black. Fusion returns 0–1 values that
  overshoot to 1.52, and the driver's scale test was too low. It was fixed and rerun; no other output
  was affected.

**Still to run (learning-based):** Ucolor, PUIE-Net, NU2Net, PUGAN, Semi-UIR, HCLR-Net. These need
weights (several on Baidu). PCFB has no public code on GitHub.
