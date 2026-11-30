"""NDVI scaling/QA tests — v1's approach ported to the v2 functions."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from importlib import import_module
optical = import_module("02_optical")


def ls_ndvi(red=10000, nir=20000, qa=0, radsat=0, aerosol=0):
    a = [np.array([v], dtype=np.int64) for v in (red, nir, qa, radsat, aerosol)]
    ndvi, valid = optical.ndvi_landsat(*a)
    return ndvi[0], valid[0]


class TestLandsatNDVI(unittest.TestCase):
    def test_offset_applied_before_ndvi(self):
        ndvi, valid = ls_ndvi()
        self.assertTrue(valid)
        # (0.35-0.075)/(0.35+0.075) with scaled reflectances 0.075 and 0.35
        self.assertAlmostEqual(ndvi, (0.35 - 0.075) / (0.35 + 0.075), places=6)
        self.assertNotAlmostEqual(ndvi, (20000 - 10000) / 30000, places=3)

    def test_qa_pixel_bits_rejected(self):
        for bit in [0, 1, 2, 3, 4, 5]:
            _, valid = ls_ndvi(qa=1 << bit)
            self.assertFalse(valid, f"QA_PIXEL bit {bit} must reject")
        _, valid = ls_ndvi(qa=1 << 7)  # water flag alone is not a reject (v1)
        self.assertTrue(valid)

    def test_radsat_and_aerosol(self):
        for bit in [3, 4, 11]:
            _, valid = ls_ndvi(radsat=1 << bit)
            self.assertFalse(valid)
        _, valid = ls_ndvi(aerosol=3 << 6)
        self.assertFalse(valid)
        _, valid = ls_ndvi(red=0)
        self.assertFalse(valid)


class TestSentinel2NDVI(unittest.TestCase):
    def test_scaling_and_scl(self):
        red = np.array([[1000.0]])
        nir = np.array([[4000.0]])
        scl = np.array([[4]])  # vegetation
        ndvi, valid = optical.ndvi_sentinel2(red, nir, scl)
        self.assertTrue(valid[0, 0])
        self.assertAlmostEqual(ndvi[0, 0], (0.4 - 0.1) / 0.5, places=6)
        for bad in [3, 8, 9, 10, 11]:
            _, valid = optical.ndvi_sentinel2(red, nir, np.array([[bad]]))
            self.assertFalse(valid[0, 0], f"SCL {bad} must reject")


if __name__ == "__main__":
    unittest.main()
