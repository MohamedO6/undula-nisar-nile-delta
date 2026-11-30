"""O-1 grid-alignment tests for step 04 (NISAR GCOV -> analysis grid).

The v1 approach (crop native pixels, then 5x5 block_mean) silently
assumed the GCOV grid origin coincides with the 50 m analysis grid.
These tests pin the v2 behaviour: explicit transform assertion, centre
offset measurement, and average-resampling onto the exact target grid.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import CELL_M, GRID_N, site_window_utm  # noqa: E402
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "nisar04", Path(__file__).resolve().parents[1] / "src" / "04_nisar.py")
nisar04 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nisar04)


def test_assert_aligned_accepts_target_grid():
    t = nisar04.target_grid_transform("S0")
    nisar04.assert_grid_aligned(np.zeros((GRID_N, GRID_N)), t, "S0")


def test_assert_aligned_rejects_wrong_shape():
    t = nisar04.target_grid_transform("S0")
    with pytest.raises(ValueError, match="shape"):
        nisar04.assert_grid_aligned(np.zeros((GRID_N - 1, GRID_N)), t, "S0")


def test_assert_aligned_rejects_shifted_transform():
    from rasterio.transform import Affine
    t = nisar04.target_grid_transform("S0")
    shifted = Affine(t.a, t.b, t.c + CELL_M, t.d, t.e, t.f)
    with pytest.raises(ValueError, match="transform"):
        nisar04.assert_grid_aligned(np.zeros((GRID_N, GRID_N)), shifted, "S0")


def test_grid_offset_zero_for_coregistered_centres():
    left, bottom, right, top = site_window_utm("S0")
    x = left + CELL_M / 2 + CELL_M * np.arange(GRID_N)
    y = top - CELL_M / 2 - CELL_M * np.arange(GRID_N)
    ox, oy = nisar04.grid_offset_m(x, y, "S0")
    assert abs(ox) < 1e-6 and abs(oy) < 1e-6


def test_grid_offset_detects_20m_shift():
    left, bottom, right, top = site_window_utm("S0")
    x = left + CELL_M / 2 + 20.0 + CELL_M * np.arange(GRID_N)
    y = top - CELL_M / 2 - CELL_M * np.arange(GRID_N)
    ox, oy = nisar04.grid_offset_m(x, y, "S0")
    assert abs(ox - 20.0) < 1e-6 and abs(oy) < 1e-6


def test_reproject_constant_field_stays_constant_and_aligned():
    # Synthetic native 10 m grid, deliberately offset by (20, -30) m
    # from the analysis grid: the v1 failure mode.
    from rasterio.transform import Affine
    left, bottom, right, top = site_window_utm("S0")
    native = np.full((2100, 2100), 0.01, dtype=np.float32)
    src_t = Affine(10.0, 0.0, left - 30.0, 0.0, -10.0, top + 20.0)
    out = nisar04.reproject_to_grid(native, src_t, 32636, "S0")
    assert out.shape == (GRID_N, GRID_N)
    finite = out[np.isfinite(out)]
    assert finite.size > 0.9 * GRID_N * GRID_N
    assert np.allclose(finite, 0.01, atol=1e-6)
