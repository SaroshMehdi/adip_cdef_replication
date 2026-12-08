"""Luminance compensation from ICSP's illumination step (not in CDEF; replaces BIMEF when chosen).

ICSP (Hou et al., IEEE TCSVT 2024); equations are that paper's. channel="max"
takes the initial illumination from the brightest channel, as LIME does.
See NOTES.md.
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
    """Eq. 7: the brightest intensity in a patch, smoothed by a guided filter.
    channel: "mean" (HSI, as in ICSP) or "max" (as in LIME)."""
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
