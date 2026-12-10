import numpy as np
import pytest

from app.core.grid import build_grid, crop_multiple, downsample
from app.core.metrics import evaluate, to_uint8
from app.core.references import reference_zoom
from app.core.solver import gauss_seidel


def smooth_image(h=48, w=48):
    y, x = np.mgrid[0:h, 0:w]
    r = 127 + 100 * np.sin(x / 9.0)
    g = 127 + 100 * np.cos(y / 11.0)
    b = 127 + 60 * np.sin((x + y) / 14.0)
    return np.stack([r, g, b], axis=2).astype(np.uint8)


@pytest.mark.parametrize("s", [2, 3, 4])
def test_mask_fraction_and_fixed_positions(s):
    small = smooth_image(10, 12)
    U, B = build_grid(small, s)
    assert U.shape == (10 * s, 12 * s, 3)
    assert B.sum() == B.size - 10 * 12                 # 1 - 1/s^2 son incognitas
    assert B[::s, ::s].sum() == 0                      # originales fijos
    assert np.array_equal(U[::s, ::s], small.astype(float))


def test_four_neighbours_mean_on_tiny_grid():
    """Una incognita rodeada de valores fijos = promedio exacto (ecuacion 1)."""
    u = np.array([[0, 100, 0], [100, 0, 200], [0, 200, 0]], dtype=float)[:, :, None]
    B = np.zeros((3, 3), dtype=np.uint8)
    B[1, 1] = 1
    r = gauss_seidel(u, B, eps_s=1e-6, max_iter=50, vecinos=4)
    assert r["U"][1, 1, 0] == pytest.approx((100 + 200 + 100 + 200) / 4)
    assert r["converged"]


def test_known_pixels_never_change_and_converges():
    small = smooth_image(20, 20)
    U, B = build_grid(small, 2)
    r = gauss_seidel(U, B, eps_s=0.01, max_iter=2000)
    assert r["converged"]
    assert np.array_equal(r["U"][::2, ::2], small.astype(float))
    assert r["history"][-1] < 0.01
    assert r["history"][0] > r["history"][-1]


def test_gs_beats_nearest_on_smooth_image():
    ref = crop_multiple(smooth_image(64, 64), 2)
    small = downsample(ref, 2)
    U, B = build_grid(small, 2)
    gs = to_uint8(gauss_seidel(U, B, eps_s=0.01, max_iter=3000)["U"])
    near = reference_zoom(small, 2, "nearest")
    assert evaluate(ref, gs)["mse"] < evaluate(ref, near)["mse"]


@pytest.mark.parametrize("method", ["nearest", "bilinear", "bicubic"])
@pytest.mark.parametrize("s", [2, 3, 4])
def test_references_use_same_grid_as_gs(method, s):
    """Cada pixel pequeno (i, j) debe quedar intacto en (s*i, s*j), como en la rejilla de GS."""
    small = np.random.default_rng(0).integers(0, 256, (9, 7, 3), dtype=np.uint8)
    big = reference_zoom(small, s, method)
    assert big.shape == (9 * s, 7 * s, 3)
    assert np.array_equal(big[::s, ::s], small)


def test_eight_neighbours_runs():
    U, B = build_grid(smooth_image(16, 16), 3)
    r = gauss_seidel(U, B, eps_s=0.1, max_iter=500, vecinos=8)
    assert r["iterations"] >= 1


def test_invalid_neighbourhood():
    U, B = build_grid(smooth_image(8, 8), 2)
    with pytest.raises(ValueError):
        gauss_seidel(U, B, vecinos=6)
