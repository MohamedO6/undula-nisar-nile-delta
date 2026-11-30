"""Step 02b part-2 confounder contracts: SMAP, ERA5, WorldCover."""
import sys
import unittest
from importlib import import_module
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
conf = import_module("02b_confounders")

SITES = ["S0", "S1", "S2", "S3", "S4"]
SEASON_DAYS = 153  # 2026-06-01 .. 2026-10-31


class TestPureFunctions(unittest.TestCase):
    def test_site_pixel_stats_excludes_fill(self):
        lat = np.array([[31.0, 31.0], [31.1, 31.1]])
        lon = np.array([[30.9, 31.0], [30.9, 31.0]])
        sm = np.array([[0.20, -9999.0], [0.30, 0.40]])
        med, n_valid, n_pix = conf.site_pixel_stats(
            lat, lon, sm, (30.85, 30.95, 31.05, 31.15))
        self.assertEqual(n_pix, 4)
        self.assertEqual(n_valid, 3)
        self.assertAlmostEqual(med, 0.30)

    def test_site_pixel_stats_empty_window(self):
        lat = np.array([[31.0]])
        lon = np.array([[30.9]])
        sm = np.array([[0.25]])
        med, n_valid, n_pix = conf.site_pixel_stats(
            lat, lon, sm, (32.0, 32.0, 33.0, 33.0))
        self.assertEqual((n_valid, n_pix), (0, 0))
        self.assertTrue(np.isnan(med))

    def test_interval_precip(self):
        daily = pd.DataFrame({
            "date": pd.date_range("2026-06-01", periods=10).strftime("%Y-%m-%d"),
            "precip_mm": [1.0] * 10})
        out = conf.interval_precip(daily, ["2026-06-04", "2026-06-10"])
        self.assertEqual(out.loc[0, "precip_interval_mm"], 4.0)   # Jun 1-4
        self.assertEqual(out.loc[0, "interval_days"], 4)
        self.assertEqual(out.loc[1, "precip_interval_mm"], 6.0)   # Jun 5-10
        self.assertEqual(out.loc[1, "interval_days"], 6)


class TestSmapFile(unittest.TestCase):
    def test_daily_series_contract(self):
        for site in SITES:
            df = conf.load_smap(site)
            self.assertEqual(len(df), SEASON_DAYS, site)
            self.assertTrue(df["date"].is_unique, site)
            # SMAP revisit is 2-3 days: AM-only daily composites have
            # genuine swath gaps; the AM+PM series must cover most days
            self.assertGreater(df["sm_am"].notna().mean(), 0.30, site)
            self.assertGreater(df["sm_daily"].notna().mean(), 0.55, site)
            for col in ("sm_am", "sm_pm", "sm_daily"):
                v = df[col].dropna()
                self.assertTrue(v.between(0.0, 0.65).all(), (site, col))
            self.assertTrue((df["n_valid_pixels"] <=
                             df["n_pixels_window"]).all(), site)
            self.assertTrue((df["n_valid_pixels_pm"] <=
                             df["n_pixels_window"]).all(), site)
            # sm_daily must equal sm_am wherever AM exists
            both = df.dropna(subset=["sm_am"])
            self.assertTrue(np.allclose(both["sm_daily"], both["sm_am"]),
                            site)

    def test_nisar_date_subset(self):
        for site in SITES:
            sub = conf.load_smap(site, on="nisar")
            self.assertEqual(len(sub), len(conf.nisar_dates(site)), site)
            self.assertTrue(sub["on_nisar_date"].all(), site)


class TestEra5File(unittest.TestCase):
    def test_daily_series_contract(self):
        for site in SITES:
            df = conf.load_era5(site)
            self.assertEqual(len(df), SEASON_DAYS, site)
            self.assertTrue((df["precip_mm"] >= 0).all(), site)
            self.assertTrue(df["t2m_mean_c"].between(10, 42).all(), site)
            # Delta summer is dry: season total must be small
            self.assertLess(df["precip_mm"].sum(), 60.0, site)

    def test_intervals_cover_nisar_dates(self):
        for site in SITES:
            iv = conf.load_era5_intervals(site)
            self.assertEqual(len(iv), len(conf.nisar_dates(site)), site)
            self.assertTrue((iv["precip_interval_mm"] >= 0).all(), site)
            self.assertTrue((iv["interval_days"] > 0).all(), site)


class TestWorldCoverFile(unittest.TestCase):
    def test_wide_loader_contract(self):
        for site in SITES:
            df = conf.load_worldcover_shares(site)
            self.assertEqual(len(df), 1600, site)
            self.assertTrue(df["block"].is_unique, site)
            share_cols = [c for c in df.columns if c.startswith("wc_")]
            self.assertTrue(df[share_cols].apply(
                lambda c: c.between(0, 1).all()).all(), site)
            # every cell has a class -> per-block shares sum to ~1
            self.assertGreater(df[share_cols].sum(axis=1).median(), 0.98, site)

    def test_cropland_dominant_and_s2_wettest(self):
        means = {s: conf.load_worldcover_shares(s).mean(numeric_only=True)
                 for s in SITES}
        for s in SITES:
            self.assertGreater(means[s]["wc_cropland"], 0.5, s)
        self.assertGreater(means["S2"]["wc_water"], means["S0"]["wc_water"])


if __name__ == "__main__":
    unittest.main()
