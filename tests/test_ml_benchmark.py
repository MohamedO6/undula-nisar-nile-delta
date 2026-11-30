"""Step 06 (ML added-value benchmark) — leakage and design unit tests.

These tests pin the three properties that make the ML module defensible
in peer review (docs/ML_MODULE.md):
  (a) no leakage — preprocessing statistics (imputer/scaler) are fitted on
      training folds only, never on the full panel;
  (b) Leave-One-Site-Out folds never mix sites across train/test;
  (c) the ablation feature groups are disjoint and complete, with
      A subset C subset D (paired ablation ladder).
Plus: spatially blocked folds never split a 2 km super-block, and the
date matcher is the step-05 v1 rule. All tests use synthetic data only.
"""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
_spec = importlib.util.spec_from_file_location(
    "ml_benchmark", SRC / "06_ml_benchmark.py")
ml = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ml)


def synthetic_panel(n_sites=3, blocks_per_site=12, n_dates=6, seed=7):
    """Small panel with the module's exact column names."""
    rng = np.random.default_rng(seed)
    rows = []
    for si in range(n_sites):
        site = f"S{si}"
        for b in range(blocks_per_site):
            block_id = b  # small ids keep superblock_id() well-defined
            base = rng.normal(0.35, 0.05)
            for d in range(n_dates):
                ndvi = base + 0.1 * np.sin(d / 2.0) + rng.normal(0, 0.01)
                rows.append({
                    "site": site, "block_id": block_id,
                    "date": f"2026-0{6 + (d // 3)}-{10 + d:02d}",
                    "superblock": ml.superblock_id(block_id),
                    "ndvi": ndvi,
                    "vv_db": -9 + rng.normal(0, 0.3),
                    "vh_db": -18 + rng.normal(0, 0.3),
                    "vv_minus_vh_db": 9 + rng.normal(0, 0.3),
                    "rvi_s1": 0.45 + rng.normal(0, 0.03),
                    "hh_db": -7 + rng.normal(0, 0.3),
                    "hv_db": -19 + rng.normal(0, 0.3),
                    "hh_minus_hv_db": 12 + rng.normal(0, 0.3),
                    "rvi_nisar": 0.25 + rng.normal(0, 0.03),
                    "sm_daily": 0.2 + rng.normal(0, 0.02),
                    "precip_12d": rng.uniform(0, 5),
                    "t2m_mean_12d": 30 + rng.normal(0, 1),
                    "rice_share_2023": rng.uniform(0, 1),
                    "doy": 170.0 + d * 12,
                })
    df = pd.DataFrame(rows)
    return ml.add_anomaly_target(df)


class TestNoLeakage(unittest.TestCase):
    def test_scaler_statistics_come_from_train_fold_only(self):
        df = synthetic_panel()
        # Make the held-out site wildly different so train-only and
        # full-panel statistics are unmistakably different.
        df.loc[df["site"] == "S2", "hh_db"] += 100.0
        cols = ml.ablation_features("B_nisar_only")
        X, y = df[cols], df["ndvi_anomaly"].values
        splits = dict((s, (tr, te)) for s, tr, te in ml.loso_splits(df))
        tr, te = splits["S2"]
        _, pipe = ml.run_fold(X, y, tr, te, "ridge")
        scaler_mean = pipe.named_steps["scaler"].mean_
        imputer_stat = pipe.named_steps["imputer"].statistics_
        train_X = X.iloc[tr]
        np.testing.assert_allclose(scaler_mean, train_X.mean().values)
        np.testing.assert_allclose(imputer_stat, train_X.median().values)
        # ... and NOT the full-panel statistics (that would be leakage)
        self.assertFalse(np.allclose(scaler_mean, X.mean().values))

    def test_imputer_uses_train_median_with_nans(self):
        df = synthetic_panel()
        # NaNs inside a *training* fold: rows 72:77 belong to S1, which is
        # in the training set when S0 is held out (72 rows per site here)
        df.loc[df.index[72:77], "hv_db"] = np.nan
        cols = ml.ablation_features("B_nisar_only")
        X, y = df[cols], df["ndvi_anomaly"].values
        splits = dict((s, (tr, te)) for s, tr, te in ml.loso_splits(df))
        tr, _ = splits["S0"]
        _, pipe = ml.run_fold(X, y, tr, splits["S0"][1], "ridge")
        np.testing.assert_allclose(
            pipe.named_steps["imputer"].statistics_,
            X.iloc[tr].median().values)


class TestLOSOFolds(unittest.TestCase):
    def test_loso_never_mixes_sites(self):
        df = synthetic_panel(n_sites=4)
        seen_test_sites = []
        for held, tr, te in ml.loso_splits(df):
            train_sites = set(df["site"].values[tr])
            test_sites = set(df["site"].values[te])
            self.assertEqual(test_sites, {held})
            self.assertNotIn(held, train_sites)
            self.assertFalse(train_sites & test_sites)
            self.assertEqual(len(tr) + len(te), len(df))
            seen_test_sites.append(held)
        self.assertEqual(sorted(seen_test_sites),
                         sorted(df["site"].unique()))


class TestSpatialFolds(unittest.TestCase):
    def test_superblocks_never_split(self):
        df = synthetic_panel(n_sites=2, blocks_per_site=40)
        key = (df["site"] + "_" + df["superblock"].astype(str)).values
        for _, tr, te in ml.spatial_splits(df, n_splits=4):
            self.assertFalse(set(key[tr]) & set(key[te]))


class TestAblationGroups(unittest.TestCase):
    def test_groups_disjoint_and_complete(self):
        groups = list(ml.FEATURE_GROUPS.values())
        flat = [f for g in groups for f in g]
        self.assertEqual(len(flat), len(set(flat)), "groups must be disjoint")
        self.assertEqual(set(ml.ablation_features("D_full")), set(flat),
                         "D must be exactly the union of all groups")

    def test_ablation_ladder(self):
        a = set(ml.ablation_features("A_s1_only"))
        b = set(ml.ablation_features("B_nisar_only"))
        c = set(ml.ablation_features("C_s1_nisar"))
        d = set(ml.ablation_features("D_full"))
        self.assertFalse(a & b, "S1 and NISAR groups must be disjoint")
        self.assertEqual(c, a | b)
        self.assertTrue(a < c < d, "ablation ladder A < C < D must nest")
        # NISAR added-value contrast is C vs A: the only difference is NISAR
        self.assertEqual(c - a, b)


class TestMatchingAndTargets(unittest.TestCase):
    def test_match_dates_v1_rule(self):
        pairs = ml.match_dates(["2026-06-23", "2026-07-05"],
                               ["2026-06-19", "2026-06-27", "2026-07-05"])
        # tie at +/-4 d prefers the earlier date; exact date matches itself
        self.assertEqual(pairs["2026-06-23"], "2026-06-19")
        self.assertEqual(pairs["2026-07-05"], "2026-07-05")

    def test_anomaly_is_block_demeaned(self):
        df = synthetic_panel()
        means = df.groupby(["site", "block_id"])["ndvi_anomaly"].mean()
        np.testing.assert_allclose(means.values, 0.0, atol=1e-10)

    def test_diff_panel_rows_and_columns(self):
        df = synthetic_panel(n_dates=6)
        dp = ml.make_diff_panel(df)
        n_blocks = df.groupby(["site", "block_id"]).ngroups
        self.assertEqual(len(dp), n_blocks * 5)  # 6 dates -> 5 differences
        for col in ml.ablation_features("D_full") + ["d_ndvi"]:
            self.assertIn(col, dp.columns)


if __name__ == "__main__":
    unittest.main()
