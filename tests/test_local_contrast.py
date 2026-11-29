"""Locally adaptive contrast enhancement (MLLE, Zhang et al. 2022, Eqs. 10-14)."""
import numpy as np
import pytest

from cdef_paper.color_spaces import rgb_to_lab
from cdef_paper.local_contrast import enhance_luminance, local_contrast, local_mean
from cdef_paper.pipeline import enhance, load_config


def test_local_mean_is_the_block_average():
    img = np.arange(49, dtype=np.float64).reshape(7, 7)
    assert np.isclose(local_mean(img, 3)[3, 3], img[2:5, 2:5].mean())


def test_eq12_13_by_hand_without_refinement():
    rng = np.random.default_rng(0)
    lum = 0.5 + 0.02 * rng.standard_normal((40, 40))  # low local contrast
    lum[:, 20:] += 0.3                                 # a large global step
    out = enhance_luminance(lum, block=5, beta=2.0, refine=False)
    mean = local_mean(lum, 5)
    var = local_mean(lum * lum, 5) - mean ** 2
    alpha = np.minimum(lum.var() / var, 2.0)
    expected = np.clip(mean + alpha * (lum - mean), 0, 1)
    assert np.allclose(out[10, 5], expected[10, 5]) and np.allclose(out[10, 30], expected[10, 30])


def test_gain_is_capped_at_beta():
    rng = np.random.default_rng(1)
    lum = np.clip(0.5 + 0.01 * rng.standard_normal((30, 30)), 0, 1)
    lum[:, 15:] += 0.4
    out = enhance_luminance(lum, block=5, beta=2.0, refine=False)
    mean = local_mean(lum, 5)
    assert np.all(np.abs(out - mean) <= 2.0 * np.abs(lum - mean) + 1e-9)


def test_flat_image_is_unchanged():
    lum = np.full((20, 20), 0.4)
    assert np.allclose(enhance_luminance(lum), 0.4)


def test_std_spread_gives_a_smaller_gain_than_variance_when_local_is_flatter():
    rng = np.random.default_rng(2)
    lum = 0.5 + 0.05 * rng.standard_normal((40, 40))
    lum[:, 20:] += 0.2
    var = enhance_luminance(lum, block=5, beta=10.0, spread="variance", refine=False)
    std = enhance_luminance(lum, block=5, beta=10.0, spread="std", refine=False)
    assert np.abs(var - lum).mean() > np.abs(std - lum).mean()


def test_unknown_spread_is_rejected():
    with pytest.raises(ValueError):
        enhance_luminance(np.zeros((5, 5)), spread="range")


def test_only_l_changes(greenish):
    out = local_contrast(greenish, refine=False)
    lab_in, lab_out = rgb_to_lab(greenish), rgb_to_lab(out)
    inside = (out > 0.01).all(axis=2) & (out < 0.99).all(axis=2)  # away from clipping
    assert np.allclose(lab_in[..., 1:][inside], lab_out[..., 1:][inside], atol=0.5)
    assert not np.allclose(lab_in[..., 0], lab_out[..., 0])


@pytest.mark.parametrize("at", ["output", "f1", "f1f2"])
def test_pipeline_positions(bluish, at):
    cfg = load_config()
    cfg["local_contrast"] = {"at": at}
    out, _ = enhance(bluish, cfg)
    assert out.shape == bluish.shape and not np.array_equal(out, enhance(bluish, load_config())[0])


def test_unknown_position_is_rejected(greenish):
    cfg = load_config()
    cfg["local_contrast"] = {"at": "f9"}
    with pytest.raises(ValueError):
        enhance(greenish, cfg)


def test_eq17_scales_up_the_weaker_channel():
    from cdef_paper.local_contrast import color_balance
    a = np.full((4, 4), 0.0)       # offset: 128
    b = np.full((4, 4), -28.0)     # offset: 100, the weaker one
    a2, b2 = color_balance(a, b)
    assert np.allclose(a2, a) and np.allclose(b2 + 128, 100 + (128 - 100) / 228 * 100)


def test_eq17_leaves_balanced_channels_alone():
    from cdef_paper.local_contrast import color_balance
    a = np.full((3, 3), 5.0)
    assert all(np.allclose(x, a) for x in color_balance(a, a.copy()))



def test_clahe_option_equalizes_only_lightness(greenish):
    from skimage.exposure import equalize_adapthist
    out = local_contrast(greenish, method="clahe")
    lum = rgb_to_lab(greenish)[..., 0] / 100.0
    h, w = lum.shape
    expected = equalize_adapthist(lum, kernel_size=(h // 8, w // 8), clip_limit=0.01, nbins=256)
    lab_in, lab_out = rgb_to_lab(greenish), rgb_to_lab(out)
    inside = (out > 0.01).all(axis=2) & (out < 0.99).all(axis=2)  # away from gamut clipping
    assert np.allclose(lab_out[..., 0][inside], 100 * expected[inside], atol=0.1)
    assert np.allclose(lab_out[..., 1:][inside], lab_in[..., 1:][inside], atol=0.1)


def test_unknown_local_contrast_method_is_rejected(greenish):
    with pytest.raises(ValueError):
        local_contrast(greenish, method="unsharp")


def test_clahe_configs_change_only_the_output(greenish):
    for name, plain in [("clahe_output", "../config.yaml"), ("icsp_clahe", "icsp_luminance.yaml")]:
        cfg = load_config(f"cdef_paper/extensions/{name}.yaml")
        assert cfg["local_contrast"]["method"] == "clahe" and cfg["local_contrast"]["at"] == "output"
        out, debug = enhance(greenish, cfg)
        plain_out, plain_debug = enhance(greenish, load_config(f"cdef_paper/extensions/{plain}"))
        assert np.allclose(debug["F1"], plain_debug["F1"]) and np.allclose(debug["F4"], plain_debug["F4"])
        assert not np.allclose(out, plain_out)
