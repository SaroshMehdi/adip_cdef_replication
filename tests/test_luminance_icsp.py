"""ICSP's illumination step (Hou et al. 2024), an option in place of BIMEF."""
import numpy as np

from cdef_paper import luminance_icsp as L
from cdef_paper.pipeline import enhance, load_config


def test_grad_adjoint_is_the_adjoint_of_grad():
    rng = np.random.default_rng(0)
    x, gx, gy = rng.random((3, 9, 7))
    ax, ay = L.grad(x)
    assert np.isclose((ax * gx).sum() + (ay * gy).sum(), (x * L.grad_adjoint(gx, gy)).sum())


def test_initial_illumination_is_at_least_the_intensity():
    rng = np.random.default_rng(1)
    img = rng.random((30, 40, 3))
    assert np.all(L.initial_illumination(img) >= L.hsi_intensity(img) - 1e-9)


def test_eq17_amplifies_weak_gradients_more():
    b = np.tile(np.linspace(0, 1, 50) ** 3, (5, 1))  # weak gradients on the left
    gx, _ = L.guided_gradient(b)
    g, _ = L.grad(b)
    gain = gx[:, :-1] / np.where(g[:, :-1] == 0, 1, g[:, :-1])
    assert gain[2, 3] > gain[2, 45] >= 1.0


def test_solve_illumination_satisfies_the_normal_equations():
    rng = np.random.default_rng(2)
    img = rng.random((12, 10, 3)); a = rng.random((12, 10, 3)) + 0.5
    gx, gy = rng.random((2, 12, 10)) * 0.1
    b = L.solve_illumination(img, a, gx, gy, 5.0, np.ones((12, 10)), tol=1e-10, maxiter=500)
    lhs = (a * a).sum(2) * b + 5.0 * L.grad_adjoint(*L.grad(b))
    assert np.allclose(lhs, (a * img).sum(2) + 5.0 * L.grad_adjoint(gx, gy), atol=1e-6)


def test_brightens_and_keeps_colour_ratios(bluish):
    out, k = L.luminance_compensation(bluish, gamma=0.6)
    assert k == 1.0 and out.shape == bluish.shape and out.mean() > bluish.mean()
    inside = (out < 0.99).all(axis=2) & (bluish > 0.02).all(axis=2)
    ratio = out[inside] / bluish[inside]
    assert np.allclose(ratio, ratio[:, :1], rtol=1e-3)  # one gain per pixel for R, G and B


def test_pipeline_uses_icsp_when_chosen(greenish):
    cfg = load_config("cdef_paper/extensions/icsp_luminance.yaml")
    _, debug = enhance(greenish, cfg)
    assert np.allclose(debug["luminance"], L.luminance_compensation(greenish, **cfg["luminance_icsp"])[0])


def test_brightest_channel_illumination_covers_every_channel():
    rng = np.random.default_rng(3)
    img = rng.random((30, 40, 3))
    assert np.all(L.initial_illumination(img, channel="max") >= img.max(axis=2) - 1e-9)


def test_brightest_channel_stops_a_colour_cast_from_clipping():
    # A strong green cast like UIEB 909_img_: the HSI mean is far below green.
    rng = np.random.default_rng(4)
    texture = 0.85 + 0.15 * rng.random((60, 80))
    img = np.stack([0.14 * texture, 0.71 * texture, 0.05 * texture], axis=2)
    clipped = {c: (L.luminance_compensation(img, gamma=0.6, channel=c)[0] >= 0.999).any(axis=2).mean()
               for c in ("mean", "max")}
    assert clipped["mean"] > 0.5 and clipped["max"] < 0.01


def test_unknown_channel_is_rejected():
    import pytest
    with pytest.raises(ValueError):
        L.initial_illumination(np.zeros((4, 4, 3)), channel="median")


def test_combined_config_runs_icsp_and_mlle(greenish):
    cfg = load_config("cdef_paper/extensions/icsp_mlle.yaml")
    assert cfg["methods"]["luminance"] == "icsp" and cfg["luminance_icsp"]["channel"] == "max"
    assert cfg["local_contrast"] == load_config("cdef_paper/extensions/mlle_output.yaml")["local_contrast"]
    assert cfg["local_contrast"]["at"] == "output"
    out, debug = enhance(greenish, cfg)
    plain_out, plain = enhance(greenish, load_config("cdef_paper/extensions/icsp_luminance.yaml"))
    # The luminance and the fusion inputs are those of the LC fix; only the output gets the local contrast.
    assert np.allclose(debug["luminance"], plain["luminance"]) and np.allclose(debug["F1"], plain["F1"])
    assert not np.allclose(out, plain_out)
