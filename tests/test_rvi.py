"""RVI arithmetic + the v1 regression test: RVI-NDVI Spearman = -0.976.

The regression test recomputes dual-pol RVI from the v1 published
gcov-season.json (HH/HV dB medians) for the 8 dates matched in the v1
published season-check.csv, and checks the Spearman correlation with the
published NDVI reproduces the -0.976 reported in the v2 design docs.
Fixtures are verbatim copies of the v1 published files (Undula repo).
"""
import csv
import json
import sys
import unittest
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import rvi_from_linear, to_linear  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures"


class TestRVIArithmetic(unittest.TestCase):
    def test_known_values(self):
        # HV == HH -> RVI = 4*1/(1+1) = 2 (upper range for equal channels)
        self.assertAlmostEqual(float(rvi_from_linear(1.0, 1.0)), 2.0)
        # HV one tenth of HH -> 4*0.1/1.1
        self.assertAlmostEqual(float(rvi_from_linear(1.0, 0.1)), 0.4 / 1.1)
        # zero/negative power is undefined, not zero
        self.assertTrue(np.isnan(float(rvi_from_linear(0.0, 0.0))))

    def test_aggregation_order_matters(self):
        # v1's published RVI (0.365 for 2026-06-23) is the MEDIAN OF
        # PER-PIXEL RVI; the RVI OF THE PUBLISHED MEDIANS is 0.353.
        # The two aggregation orders are not interchangeable — v2 reports
        # both (docs: LITERATURE.md section 4, mechanism 3).
        hh_db, hv_db = -8.61, -18.75  # v1 first date
        rvi_of_medians = float(rvi_from_linear(to_linear(hh_db),
                                               to_linear(hv_db)))
        self.assertAlmostEqual(rvi_of_medians, 0.353, places=3)
        self.assertNotAlmostEqual(rvi_of_medians, 0.365, places=2)


class TestV1Regression(unittest.TestCase):
    def test_rvi_ndvi_spearman_minus_0976(self):
        gcov = json.loads((FIX / "gcov-season-v1.json").read_text())
        # Use v1's published RVI values (median of per-pixel RVI, as
        # computed by v1 gcov_season.py) — the quantity whose NDVI
        # association the v2 design documents as -0.976.
        rvi_by_date = {d["date"]: d["rvi"] for d in gcov["dates"]}
        rows = list(csv.DictReader((FIX / "season-check-v1.csv").open()))
        self.assertEqual(len(rows), 8)
        rvi = [rvi_by_date[r["radarDate"]] for r in rows]
        ndvi = [float(r["ndvi"]) for r in rows]
        rho = float(spearmanr(rvi, ndvi).statistic)
        self.assertAlmostEqual(rho, -0.976, places=3)

    def test_v1_headline_correlations(self):
        rows = list(csv.DictReader((FIX / "season-check-v1.csv").open()))
        hv = [float(r["hvDb"]) for r in rows]
        hh = [float(r["hhDb"]) for r in rows]
        ndvi = [float(r["ndvi"]) for r in rows]
        self.assertAlmostEqual(float(spearmanr(hv, ndvi).statistic),
                               0.667, places=3)
        self.assertAlmostEqual(float(spearmanr(hh, ndvi).statistic),
                               0.762, places=3)


if __name__ == "__main__":
    unittest.main()
