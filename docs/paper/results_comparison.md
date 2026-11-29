# Comparison with the methods in CDEF's Tables I-II

Published values are as printed in CDEF (Yuan et al., JOE 2025); they were not recomputed here. The
last two rows are this project's runs on the same four test sets. The comparison relies on the
reproduction matching the paper (URanker within 1.6% on every set; the other metrics within 3.4%,
except FDUM on UCCS, +9.2%), so read the proposed row against **both** CDEF rows.
Bold = best of the published methods and the proposed one; (n) = rank of the proposed method out of
17. CDEF's Fig. 8 argues that UCIQE and FDUM reward over-enhancement; URanker is the main metric.

## EUVP

| Method | Group | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|---|
| Raw | raw | 0.5498 | 0.4451 | 3.1454 | 30.2674 | 1.2629 |
| Fusion | traditional | 0.5887 | 0.4862 | 3.3685 | 28.3108 | 2.2816 |
| BRUIE | traditional | 0.5768 | 0.5633 | 3.5317 | 33.7322 | 2.4809 |
| UNTV | traditional | 0.6169 | **0.7735** | 3.3604 | 40.7792 | 1.8721 |
| TEBCF | traditional | 0.6158 | 0.5850 | 3.4100 | 37.3117 | 2.6352 |
| MLLE | traditional | 0.6099 | 0.6864 | 3.4309 | 60.3130 | 3.1138 |
| MCLA | traditional | 0.6287 | 0.5704 | 3.3691 | 41.3980 | 2.0983 |
| HFM | traditional | 0.6266 | 0.5622 | 3.5543 | 44.3152 | 2.8633 |
| WWPF | traditional | 0.6175 | 0.6390 | 3.5816 | 51.6863 | 2.8136 |
| PCFB | traditional | 0.6311 | 0.6717 | 3.3397 | 60.4346 | 3.0497 |
| Ucolor | learning | 0.5854 | 0.4917 | 3.3216 | 25.9732 | 2.2510 |
| PUIE-Net | learning | 0.5949 | 0.5028 | 3.3933 | 29.4387 | 2.3948 |
| NU2Net | learning | 0.6056 | 0.5234 | 3.4162 | 29.1228 | 2.5628 |
| PUGAN | learning | 0.6225 | 0.5623 | 3.4520 | 34.2554 | 2.6164 |
| Semi-UIR | learning | 0.6174 | 0.6247 | 3.4604 | 40.0095 | 2.6837 |
| HCLR-Net | learning | 0.6176 | 0.5547 | 3.4386 | 36.9287 | 2.5260 |
| CDEF (paper) | cdef | **0.6367** | 0.7062 | 3.6076 | 57.8109 | 3.3213 |
| Your CDEF (reproduction) | ours | 0.6416 | 0.7299 | 3.6080 | 58.3126 | 3.2939 |
| Proposed (LC fix + local contrast) | ours | 0.6360 (2) | 0.7284 (2) | **3.6133** (1) | **61.6040** (1) | **3.5302** (1) |

## UIEB

| Method | Group | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|---|
| Raw | raw | 0.5196 | 0.4470 | 3.0644 | 20.5141 | 0.3600 |
| Fusion | traditional | 0.5923 | 0.5386 | 3.3873 | 20.0530 | 0.5386 |
| BRUIE | traditional | 0.5882 | 0.6815 | 3.5027 | 30.3601 | 1.6142 |
| UNTV | traditional | 0.6112 | **0.8820** | 3.3763 | 31.5862 | 0.9025 |
| TEBCF | traditional | 0.6302 | 0.7398 | 3.4274 | 31.9912 | 1.9737 |
| MLLE | traditional | 0.6100 | 0.8112 | 3.4845 | **48.2163** | 2.1529 |
| MCLA | traditional | 0.6317 | 0.6458 | 3.3928 | 32.7651 | 1.2500 |
| HFM | traditional | 0.6296 | 0.6481 | 3.5700 | 32.2715 | 1.9148 |
| WWPF | traditional | 0.6142 | 0.7047 | 3.5923 | 38.7476 | 2.0473 |
| PCFB | traditional | 0.6349 | 0.7724 | 3.4461 | 45.0825 | 2.2187 |
| Ucolor | learning | 0.5691 | 0.4791 | 3.2834 | 18.1818 | 1.3124 |
| PUIE-Net | learning | 0.5854 | 0.5244 | 3.3761 | 22.3000 | 1.4561 |
| NU2Net | learning | 0.5984 | 0.5095 | 3.4106 | 20.6944 | 1.7535 |
| PUGAN | learning | 0.6366 | 0.4490 | 3.5163 | 24.6560 | 2.2260 |
| Semi-UIR | learning | 0.6166 | 0.6308 | 3.4416 | 27.8904 | 1.6838 |
| HCLR-Net | learning | 0.6128 | 0.6086 | 3.4301 | 26.3194 | 1.6895 |
| CDEF (paper) | cdef | **0.6468** | 0.8307 | 3.5544 | 45.1072 | 2.3990 |
| Your CDEF (reproduction) | ours | 0.6466 | 0.8534 | 3.5801 | 43.5743 | 2.3916 |
| Proposed (LC fix + local contrast) | ours | 0.6450 (2) | 0.8535 (2) | **3.6123** (1) | 46.3907 (2) | **2.6615** (1) |

## C60

| Method | Group | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|---|
| Raw | raw | 0.4800 | 0.2697 | 2.9000 | 17.3162 | -0.3184 |
| Fusion | traditional | 0.5735 | 0.3624 | 3.2793 | 14.8268 | 0.7695 |
| BRUIE | traditional | 0.5606 | 0.4399 | 3.4602 | 20.5583 | 1.2173 |
| UNTV | traditional | 0.5600 | 0.5703 | 3.1085 | 19.1516 | 0.3331 |
| TEBCF | traditional | 0.6219 | 0.5547 | 3.3603 | 28.6442 | 1.5781 |
| MLLE | traditional | 0.5785 | 0.4795 | 3.3440 | 31.6801 | 1.4758 |
| MCLA | traditional | 0.6151 | 0.4503 | 3.3297 | 30.6858 | 0.6019 |
| HFM | traditional | 0.5803 | 0.3810 | 3.4563 | 23.8347 | 1.2628 |
| WWPF | traditional | 0.5896 | 0.4545 | 3.4868 | 28.4286 | 1.4894 |
| PCFB | traditional | 0.6173 | 0.5223 | 3.2440 | **40.1875** | 1.3029 |
| Ucolor | learning | 0.5354 | 0.3965 | 3.1536 | 16.0207 | 0.7427 |
| PUIE-Net | learning | 0.5531 | 0.3414 | 3.3104 | 15.0898 | 0.8344 |
| NU2Net | learning | 0.5668 | 0.3606 | 3.3263 | 15.3322 | 1.1475 |
| PUGAN | learning | 0.6028 | 0.2793 | 3.4232 | 15.9356 | 1.1478 |
| Semi-UIR | learning | 0.5868 | 0.4279 | 3.3481 | 22.8843 | 1.0896 |
| HCLR-Net | learning | 0.5816 | 0.4062 | 3.3728 | 21.6596 | 0.9457 |
| CDEF (paper) | cdef | **0.6315** | 0.5832 | 3.4867 | 36.0389 | 1.8214 |
| Your CDEF (reproduction) | ours | 0.6293 | 0.5975 | 3.4991 | 35.1890 | 1.8499 |
| Proposed (LC fix + local contrast) | ours | 0.6284 (2) | **0.5963** (1) | **3.5297** (1) | 36.3747 (2) | **2.2268** (1) |

## UCCS

| Method | Group | UCIQE | FDUM | CEIQ | CCF | URanker |
|---|---|---|---|---|---|---|
| Raw | raw | 0.4111 | 0.2065 | 2.6583 | 12.7529 | -0.9443 |
| Fusion | traditional | 0.5407 | 0.3278 | 3.4730 | 20.9590 | 1.4918 |
| BRUIE | traditional | 0.5926 | 0.6105 | 3.5816 | 29.1756 | 1.4824 |
| UNTV | traditional | 0.5926 | **0.7386** | 3.4995 | 29.7982 | 1.1314 |
| TEBCF | traditional | 0.6071 | 0.6397 | 3.5223 | 34.0698 | 1.9780 |
| MLLE | traditional | 0.5741 | 0.5344 | 3.5460 | 38.3700 | 2.1640 |
| MCLA | traditional | **0.6143** | 0.5349 | 3.4258 | 28.7393 | 1.0175 |
| HFM | traditional | 0.5741 | 0.4311 | 3.6266 | 32.9098 | 2.0123 |
| WWPF | traditional | 0.5853 | 0.5080 | 3.6070 | 34.0076 | 2.1755 |
| PCFB | traditional | 0.5730 | 0.4498 | 3.4944 | 34.3967 | 2.2203 |
| Ucolor | learning | 0.5210 | 0.3367 | 3.2551 | 17.5556 | 0.7053 |
| PUIE-Net | learning | 0.5264 | 0.3422 | 3.2903 | 19.6062 | 1.1266 |
| NU2Net | learning | 0.5534 | 0.3697 | 3.3846 | 20.1309 | 1.6298 |
| PUGAN | learning | 0.5903 | 0.3646 | 3.4979 | 23.2666 | 1.6280 |
| Semi-UIR | learning | 0.5537 | 0.3581 | 3.3761 | 21.7851 | 1.3841 |
| HCLR-Net | learning | 0.5288 | 0.4130 | 3.2818 | 19.5396 | 0.9042 |
| CDEF (paper) | cdef | 0.6077 | 0.5925 | 3.6328 | 43.7368 | 2.5748 |
| Your CDEF (reproduction) | ours | 0.6112 | 0.6471 | 3.6424 | 43.3472 | 2.6113 |
| Proposed (LC fix + local contrast) | ours | 0.6046 (4) | 0.6829 (2) | **3.6592** (1) | **50.2158** (1) | **2.9046** (1) |
