# Fusion-weight analysis (141-image sample, your CDEF)

141 images. Share of the fusion weight per input: mean of its normalised weight map (Eq. 11 and the
brightness term), averaged over images; in brackets the interquartile range over images.

| Inputs | F1 (statistic TM) | F2 (gray-world TM) | F3 (CBM) | F4 (IDE) | F5 (MLLE step on the base) |
|---|---|---|---|---|---|
| CDEF (4 inputs) | 15.3% (13-16) | 12.8% (11-15) | 36.9% (34-41) | 35.0% (32-38) | - |
| With F5 | 13.0% (11-14) | 10.8% (9-12) | 31.9% (30-35) | 31.0% (27-33) | 13.4% (12-15) |

- greenish images (77): F5 share 14.5% (13-15); base share without F5 13.5% (13-14).
- bluish images (64): F5 share 12.0% (10-13); base share without F5 12.4% (11-15).

## Which factors decide the weights

Ratio to the base image (F1 if greenish, else F2) of the image mean of each factor of the weight
product (median over images, IQR in brackets):

| Input / base | Contrast | Saturation | Saliency | Exposure |
|---|---|---|---|---|
| F3 (CBM) | 2.88 (2.82-2.93) | 1.00 (1.00-1.00) | 1.74 (1.45-2.23) | 0.87 (0.79-0.91) |
| F4 (IDE) | 1.83 (1.74-2.00) | 1.00 (1.00-1.02) | 1.84 (1.48-2.11) | 0.92 (0.82-1.02) |
| F5 (MLLE step) | 1.20 (1.06-1.31) | 1.00 (1.00-1.00) | 1.10 (1.05-1.14) | 0.96 (0.94-0.98) |

Output change when F5 is added: mean |difference| 0.0071 on a 0-1 scale (median 0.0068, max 0.0300).
