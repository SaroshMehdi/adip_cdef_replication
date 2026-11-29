"""Luminance compensation from ICSP (not in CDEF; replaces BIMEF when chosen).

Hou, Li, Zhuang, Li, Sun, Li, "Non-Uniform Illumination Underwater Image
Restoration via Illumination Channel Sparsity Prior", IEEE TCSVT 34(2),
799-814, 2024 (doi:10.1109/TCSVT.2023.3290363). Equation numbers refer to
that paper.

Only ICSP's illumination step is used; its reflectance (CLAHE-guided R),
transmission and dehazing parts are left out, since CDEF has its own colour
and haze stages. In Retinex terms (Eq. 8) the image is I = B * R:

- Initial illumination B^: the brightest HSI intensity in a patch (Eq. 7),
  shared by the three channels, so R^ = I / B^ keeps the colours (Eq. 9).
- Guided gradient G = (1 + C) grad B^, C = eta * Norm(-log_sigma |grad B^|)
  (Eqs. 16-17): weak illumination gradients are amplified, which brings out
  detail in dark regions.
- B minimises Eq. 14's illumination terms with R fixed at R^ and no medium
  (t = 1): 1/2 |I - B R^|^2 + alpha/2 |grad B - G|^2, solved by conjugate
  gradient.
- The image is relit with the brightened illumination: I * B^gamma / B^.

Choices the paper leaves open (the authors' code is compiled MATLAB and was
not used):
- How the illumination is brightened. Eq. 14's L0 term is meant to lift
  illumination below tau, but with omega <= 0 (omega = -15 in Algorithm 1)
  its exact minimiser is P = T(B) (Eq. 23's test always passes), so it has no
  effect and is left out. A gamma on B is used instead, as in Retinex methods
  such as LIME. ICSP gives no gamma, so it is a free parameter here. Matching
  the mean L* of the authors' outputs for the two sample images in their
  repository needs gamma of about 0.37 (Gl_70) and 0.8 (NF_420) with the HSI
  mean (less with channel="max"); their outputs also include the dehazing
  stages, so this only bounds the range. gamma = 0.6 lies inside it; see
  docs/paper/results_gamma.md and the sweep in results_sensitivity.md.
- The patch size of Eq. 7 and the smoothing of B^ (a guided filter, as the
  authors' utilities include one) are not given; He et al.'s 15 x 15 patch is
  used.

Deviation (option `channel`): Eq. 7 takes B^ from the HSI intensity, the mean
of R, G and B. In ICSP this is presumably harmless because its reflectance
stage absorbs colour casts; here the image is relit with B alone, and under a
strong cast the mean is far below the dominant channel, so I / B^ is well above
1 in that channel and I * B^gamma / B^ exceeds 1 wherever (I / B^) * B^gamma > 1
(UIEB 909_img_: green above 1 on 97% of pixels; on the 141-image sample, 70
images have more than 1% such pixels, docs/paper/scripts/clipping_mean_vs_max.py).
channel="max" takes B^ from the brightest of R, G and B instead, as LIME does
(Guo, Li, Ling, IEEE TIP 26(2), 982-993, 2017, doi:10.1109/TIP.2016.2639450,
Eq. 2; the text leading into Eq. 3 says this estimate "guarantees that the
recovery will not be saturated"). Then B^ >= max_c I_c (initial_illumination
keeps B^ at least the intensity) and B <= 1 (illumination clips it), so
I_c * B^gamma / B^ <= B^gamma <= 1 for every channel and pixel: the relit image
never exceeds 1, and the channels keep their ratios.
"""
import cv2
import numpy as np
from scipy.sparse.linalg import LinearOperator, cg

from .ide import guided_filter


def hsi_intensity(img):
    """The I channel of HSI: the mean of R, G and B."""
    return img.mean(axis=2)


CHANNELS = {"mean": hsi_intensity, "max": lambda img: img.max(axis=2)}  # ICSP Eq. 7 / LIME Eq. 2


def initial_illumination(img, patch=15, gf_radius=15, gf_eps=1e-3, channel="mean"):
    """Eq. 7: the brightest intensity in a patch, smoothed by a guided filter
    (guide: the intensity) so its gradient has no block edges. channel picks
    the intensity: "mean" (HSI, as in ICSP) or "max" (as in LIME)."""
    if channel not in CHANNELS:
        raise ValueError(f"unknown channel: {channel}")
    intensity = CHANNELS[channel](img)
    local_max = cv2.dilate(intensity, np.ones((patch, patch), np.uint8), borderType=cv2.BORDER_REFLECT)
    smooth = guided_filter(intensity, local_max, gf_radius, gf_eps)
    return np.clip(np.maximum(smooth, intensity), 1e-3, 1.0)


def normalize(x):
    low, high = float(x.min()), float(x.max())
    return (x - low) / max(high - low, 1e-12)


def grad(x):
    """Forward differences, zero at the last row/column (Neumann boundary)."""
    gx = np.zeros_like(x)
    gy = np.zeros_like(x)
    gx[:, :-1] = x[:, 1:] - x[:, :-1]
    gy[:-1, :] = x[1:, :] - x[:-1, :]
    return gx, gy


def grad_adjoint(gx, gy):
    """The adjoint of grad (a negative divergence)."""
    out = np.zeros_like(gx)
    out[:, :-1] -= gx[:, :-1]
    out[:, 1:] += gx[:, :-1]
    out[:-1, :] -= gy[:-1, :]
    out[1:, :] += gy[:-1, :]
    return out


def guided_gradient(illumination, sigma=10.0, eta=2.0, eps=1e-4):
    """Eqs. 16-17: G = (1 + C) grad B^, C = eta * Norm(-log_sigma |grad B^|)."""
    out = []
    for g in grad(illumination):
        c = eta * normalize(-np.log(np.abs(g) + eps) / np.log(sigma))
        out.append((1.0 + c) * g)
    return out


def solve_illumination(img, a, gx, gy, alpha, start, tol=1e-4, maxiter=100):
    """B minimising 1/2 sum_c |I_c - B A_c|^2 + alpha/2 |grad B - G|^2:
    (sum_c A_c^2 + alpha grad^T grad) B = sum_c A_c I_c + alpha grad^T G."""
    h, w = start.shape
    diag = (a * a).sum(axis=2)
    rhs = (a * img).sum(axis=2) + alpha * grad_adjoint(gx, gy)

    def matvec(v):
        v = v.reshape(h, w)
        return (diag * v + alpha * grad_adjoint(*grad(v))).ravel()

    op = LinearOperator((h * w, h * w), matvec=matvec, dtype=np.float64)
    b, _ = cg(op, rhs.ravel(), x0=start.ravel(), rtol=tol, maxiter=maxiter)
    return b.reshape(h, w)


def illumination(img, alpha=67.0, sigma=10.0, eta=2.0, patch=15, gf_radius=15, gf_eps=1e-3, channel="mean"):
    """B^ (Eq. 7) and the gradient-guided B (Eqs. 14, 16-17)."""
    b0 = initial_illumination(img, patch, gf_radius, gf_eps, channel)
    r_hat = img / b0[..., None]  # Eq. 9
    gx, gy = guided_gradient(b0, sigma, eta)
    b = solve_illumination(img, r_hat, gx, gy, alpha, b0)
    return b0, np.clip(b, 1e-3, 1.0)


def luminance_compensation(img, gamma=0.6, **settings):
    """CDEF's luminance step with ICSP's illumination in place of BIMEF:
    I * B^gamma / B^. Returns (image, 1.0); there is no exposure ratio k."""
    img = np.clip(img.astype(np.float64), 0.0, 1.0)
    b0, b = illumination(img, **settings)
    out = img * (np.power(b, gamma) / b0)[..., None]
    return np.clip(out, 0.0, 1.0).astype(np.float32), 1.0
