"""Locally adaptive contrast enhancement of the L channel (not in CDEF).

Zhang, Zhuang, Sun, Li, Kwong, Li, "Underwater Image Enhancement via Minimal
Color Loss and Locally Adaptive Contrast Enhancement" (MLLE), IEEE TIP 31,
2022, Sec. III-C-1 (doi:10.1109/TIP.2022.3177129). Equation numbers refer to
that paper.

For the block B around each pixel, the local mean u_B and spread s_B come from
the integral and squared integral maps (Eqs. 10-11; a box filter computes the
same sums). The high-frequency part L - u_B is amplified by
alpha = s_G / s_B, with s_G the spread of the whole image, and alpha is capped
at beta (Eqs. 12-13). A guided filter then removes amplified noise (Eq. 14).

Choices the paper leaves open:
- Eq. 11 defines the spread as the variance, so alpha is a ratio of
  variances (spread="variance"); spread="std" uses standard deviations, as
  most adaptive contrast enhancement does.
- Blocks are taken around every pixel (a sliding window), which is what the
  integral maps make cheap.
- Eq. 14's guide is the enhanced block normalised to [0, 1]. Normalisation is
  a linear map, so with the block itself as input the guided filter is the
  edge-preserving self-guided filter. The paper gives no radius or eps.
- L is used in [0, 1] (CIELAB L / 100).

The authors' code (github.com/Li-Chongyi/MMLE_code, MIT; compiled MATLAB, run
only as a black box to check these readings) matched the standard deviation
better than the variance on every setting tried, and its final stage also
balances a* and b* (Sec. III-C-2, Eq. 17). Run on 8 images, it shifted b*
towards zero by about the amount Eq. 17 gives when a* and b* are offset by
128 (8-bit CIELAB), so color_balance() uses that offset; with signed a*, b*
the denominator of Eq. 17 can be near zero.

For comparison, method="clahe" replaces Eqs. 10-14 by contrast limited
adaptive histogram equalization (Zuiderveld, "Contrast limited adaptive
histogram equalization", Graphics Gems IV, 1994) of the same L channel, with
scikit-image's implementation and its defaults, which are those of MATLAB's
adapthisteq: an 8 x 8 grid of tiles, clip limit 0.01, 256 bins.
"""
import cv2
import numpy as np
from skimage.exposure import equalize_adapthist

from .color_spaces import lab_to_rgb, rgb_to_lab
from .ide import guided_filter


def local_mean(img, block):
    """Mean over a block x block window around every pixel (Eq. 10)."""
    return cv2.blur(img, (block, block), borderType=cv2.BORDER_REFLECT)


def enhance_luminance(lum, block=25, beta=2.0, spread="variance", refine=True, gf_radius=4, gf_eps=1e-3):
    """Eqs. 10-14 on a luminance map in [0, 1]. Returns the enhanced map in [0, 1]."""
    if spread not in ("variance", "std"):
        raise ValueError(f"unknown spread: {spread}")
    lum = lum.astype(np.float64)
    mean = local_mean(lum, block)
    variance = np.maximum(local_mean(lum * lum, block) - mean * mean, 0.0)  # Eq. 11
    global_variance = float(lum.var())
    if spread == "variance":
        local, whole = variance, global_variance
    else:
        local, whole = np.sqrt(variance), np.sqrt(global_variance)
    alpha = np.where(local > 1e-12, whole / np.maximum(local, 1e-12), beta)
    alpha = np.minimum(alpha, beta)  # Eq. 13: the cutoff
    enhanced = mean + alpha * (lum - mean)  # Eq. 12
    if refine:  # Eq. 14: guided filter, guided by the enhanced map normalised to [0, 1]
        low, high = float(enhanced.min()), float(enhanced.max())
        guide = (enhanced - low) / max(high - low, 1e-12)
        enhanced = guided_filter(guide, enhanced, gf_radius, gf_eps)
    return np.clip(enhanced, 0.0, 1.0)


def clahe_luminance(lum, tiles=8, clip_limit=0.01, nbins=256):
    """CLAHE of a luminance map in [0, 1] on a tiles x tiles grid. Returns the map in [0, 1]."""
    h, w = lum.shape
    kernel = (max(h // tiles, 1), max(w // tiles, 1))
    return equalize_adapthist(np.clip(lum, 0.0, 1.0), kernel_size=kernel, clip_limit=clip_limit, nbins=nbins)


def color_balance(a, b, offset=128.0):
    """Eq. 17: scale up the weaker of a* and b* (both offset by 128) by the
    relative difference of their means. Returns (a, b)."""
    a, b = a + offset, b + offset
    mean_a, mean_b = float(a.mean()), float(b.mean())
    total = max(mean_a + mean_b, 1e-12)
    if mean_a > mean_b:
        b = b + (mean_a - mean_b) / total * b
    elif mean_a < mean_b:
        a = a + (mean_b - mean_a) / total * a
    return a - offset, b - offset


def local_contrast(img, method="mlle", color_balance_ab=False, **settings):
    """Enhance the L channel of an RGB image in [0, 1]: MLLE's Eqs. 10-14
    (method="mlle", settings of enhance_luminance) or CLAHE (method="clahe",
    settings of clahe_luminance).

    With color_balance_ab, a* and b* are also balanced (Eq. 17), as the last
    stage of MLLE does; otherwise they are kept.
    """
    methods = {"mlle": enhance_luminance, "clahe": clahe_luminance}
    if method not in methods:
        raise ValueError(f"unknown local contrast method: {method}")
    lab = rgb_to_lab(img).astype(np.float64)
    lab[..., 0] = 100.0 * methods[method](lab[..., 0] / 100.0, **settings)
    if color_balance_ab:
        lab[..., 1], lab[..., 2] = color_balance(lab[..., 1], lab[..., 2])
    return np.clip(lab_to_rgb(lab), 0.0, 1.0).astype(np.float32)
