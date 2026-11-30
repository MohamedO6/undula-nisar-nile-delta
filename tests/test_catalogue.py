"""Catalogue parsing tests (pure functions from step 01) + panel helpers."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from importlib import import_module
cat = import_module("01_catalogue")
panel = import_module("05_panel_analysis")


class TestCMRParsing(unittest.TestCase):
    def test_validated_example_from_data_access_doc(self):
        g = {"title": "NISAR_L2_PR_GCOV_034_007_D_073_4005_DHDH_A_"
                      "20261024T164220_20261024T164254_P05036_N_F_J_001",
             "time_start": "2026-10-24T16:42:20.000Z", "links": []}
        r = cat.parse_cmr_granule(g)
        self.assertEqual(r["track"], "007")
        self.assertEqual(r["direction"], "D")
        self.assertEqual(r["frame"], "073")
        self.assertEqual(r["cycle"], 34)
        self.assertEqual(r["crid"], "P05036")
        self.assertEqual(r["date"], "2026-10-24")

    def test_provisional_crid(self):
        g = {"title": "NISAR_L2_PR_GCOV_023_129_A_017_4005_DHDH_A_"
                      "20260623T031620_20260623T031651_P05023_N_F_J_001",
             "time_start": "2026-06-23T03:16:20.000Z", "links": []}
        r = cat.parse_cmr_granule(g)
        self.assertEqual((r["track"], r["direction"], r["crid"]),
                         ("129", "A", "P05023"))


class TestSTACParsing(unittest.TestCase):
    def test_item(self):
        item = {"id": "S2B_x", "properties": {
            "datetime": "2026-08-13T08:35:59Z", "eo:cloud_cover": 12.5,
            "platform": "sentinel-2b"}}
        r = cat.parse_stac_item(item, "sentinel-2-l2a")
        self.assertEqual(r["date"], "2026-08-13")
        self.assertEqual(r["cloud_cover"], 12.5)


class TestMatchingAndStats(unittest.TestCase):
    def test_match_dates_v1_rule(self):
        # Tie at |gap| = 4 on both sides: frozen v1 rule prefers the
        # EARLIER date. (In v1 itself the 2026-06-19 scenes were rejected
        # on QA coverage before matching, so 2026-06-27 was used.)
        pairs = panel.match_dates(
            ["2026-06-23", "2026-07-05"],
            ["2026-06-27", "2026-07-05", "2026-06-19"])
        self.assertEqual(pairs["2026-06-23"], "2026-06-19")
        self.assertEqual(pairs["2026-07-05"], "2026-07-05")
        pairs = panel.match_dates(["2026-06-23"], ["2026-06-27", "2026-06-25"])
        self.assertEqual(pairs["2026-06-23"], "2026-06-25")  # nearest wins

    def test_match_dates_no_reuse_and_gap(self):
        pairs = panel.match_dates(["2026-07-05", "2026-07-06"],
                                  ["2026-07-05"])
        self.assertEqual(len(pairs), 1)
        self.assertEqual(panel.match_dates(["2026-07-05"], ["2026-07-20"]), {})

    def test_spearman_guards(self):
        self.assertIsNone(panel.spearman([1, 1, 1], [1, 2, 3]))
        self.assertIsNone(panel.spearman([1, 2], [1, 2]))
        self.assertAlmostEqual(panel.spearman([1, 2, 3], [3, 2, 1]), -1.0)

    def test_superblock_ids(self):
        # block 0 and block 1 share a 2 km super-block; block 4 (next row of
        # blocks at 500 m = block_col 4) starts the next super-block east
        self.assertEqual(panel.superblock_id(0), panel.superblock_id(1))
        self.assertNotEqual(panel.superblock_id(0), panel.superblock_id(4))


if __name__ == "__main__":
    unittest.main()
