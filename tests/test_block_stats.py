"""Per-block aggregation + NISAR/S1 block-stat helpers on synthetic grids."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import GRID_N, aggregate_blocks  # noqa: E402
from importlib import import_module
nisar = import_module("04_nisar")
s1 = import_module("03_sentinel1")


def grid(value):
    return np.full((GRID_N, GRID_N), value, dtype=np.float64)


class TestAggregateBlocks(unittest.TestCase):
    def test_constant_grid(self):
        stat, frac = aggregate_blocks(grid(0.5), grid(True))
        self.assertEqual(len(stat), 1600)
        self.assertTrue(np.allclose(stat, 0.5))
        self.assertTrue(np.allclose(frac, 1.0))

    def test_mask_excludes_cells(self):
        v = grid(1.0)
        v[:200] = 3.0
        mask = grid(True)
        mask[:200] = False
        stat, frac = aggregate_blocks(v, mask)
        # blocks fully masked -> NaN; unmasked blocks -> 1.0
        self.assertTrue(np.isnan(stat[:800]).all())
        self.assertTrue(np.allclose(stat[800:], 1.0))


class TestSensorBlockStats(unittest.TestCase):
    def test_nisar_stats(self):
        hh, hv = grid(0.1), grid(0.01)  # -10 dB, -20 dB
        out = nisar.nisar_block_stats(hh, hv, grid(True))
        self.assertTrue(np.allclose(out["hh_db"], -10.0))
        self.assertTrue(np.allclose(out["hv_db"], -20.0))
        self.assertTrue(np.allclose(out["hh_minus_hv_db"], 10.0))
        self.assertTrue(np.allclose(out["rvi_pixel_median"], 4 * 0.01 / 0.11))
        self.assertTrue(np.allclose(out["rvi_from_medians"],
                                    out["rvi_pixel_median"]))

    def test_s1_stats(self):
        vv, vh, rvi, frac = s1.s1_block_stats(grid(0.1), grid(0.01), grid(True))
        self.assertTrue(np.allclose(vv, -10.0))
        self.assertTrue(np.allclose(rvi, 4 * 0.01 / 0.11))

    def test_credentials_check_is_safe(self):
        # Returns None or a strategy name; never raises, never prompts.
        self.assertIn(nisar.credentials_available(), (None, "netrc", "environment"))


if __name__ == "__main__":
    unittest.main()
