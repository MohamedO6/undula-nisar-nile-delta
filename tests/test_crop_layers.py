"""Step 02b crop-layer contracts: rice shares + Cyran phenology calendar."""
import sys
import unittest
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
crop = import_module("02b_crop_layers")


class TestRiceShares(unittest.TestCase):
    def test_all_sites_1600_blocks_in_range(self):
        for site in ["S0", "S1", "S2", "S3", "S4"]:
            df = crop.load_crop_shares(site)
            self.assertEqual(len(df), 1600, site)
            self.assertTrue(df["block"].is_unique, site)
            v = df["rice_share_2023"]
            self.assertTrue(v.between(0, 1).all(), site)
            self.assertFalse(v.isna().any(), site)

    def test_rice_gradient_matches_design(self):
        means = {s: crop.load_crop_shares(s)["rice_share_2023"].mean()
                 for s in ["S0", "S1", "S3", "S4"]}
        # Design §2.1 ordering: S0 highest; S3/S4 low (S4 = low-rice control)
        self.assertGreater(means["S0"], means["S1"])
        self.assertGreater(means["S1"], means["S3"])
        self.assertLess(means["S4"], 0.15)


class TestPhenologyCalendar(unittest.TestCase):
    def test_cyran_table3_values(self):
        cal = crop.load_phenology_calendar().set_index("crop")
        self.assertEqual(cal.loc["rice", "plant_md"], "05-15")
        self.assertEqual(cal.loc["rice", "harvest_md"], "10-10")
        self.assertEqual(cal.loc["maize", "plant_md"], "05-01")
        self.assertEqual(cal.loc["maize", "harvest_md"], "08-10")
        self.assertTrue((cal["tolerance_days"] == 15).all())


if __name__ == "__main__":
    unittest.main()
