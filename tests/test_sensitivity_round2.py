"""Round-2 sensitivity machinery tests (Workstream H3).

The LOSO recomputation must reproduce the frozen pooled estimates of
pooled_panel.json EXACTLY when no site is dropped: it uses step 05c's
dl_meta on the per-site Fisher-z estimates stored in that file, so
any drift means the sensitivity machinery has diverged from the
confirmatory machinery.
"""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
RESULTS = ROOT / "results" / "tables"


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, SRC / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


s08 = _load("sens08", "08_sensitivity_round2.py")


def test_loso_full_pool_reproduces_pooled_panel_exactly():
    pp = json.loads((RESULTS / "pooled_panel.json").read_text())
    _df, companion = s08.loso_influence()
    assert companion["max_abs_diff_full_pool"] == 0.0
    for key, chk in companion["full_pool_machinery_check"].items():
        est_label, col = key.split(":")
        est_key = ("pooled_E1_meta" if est_label == "E1"
                   else "pooled_E1_double_anomaly_meta")
        stored = pp[est_key][col]
        per_site = stored["per_site_z"]
        est = [(s, per_site[s][0], per_site[s][1]) for s in s08.SITES]
        full = s08.p05c.dl_meta(est)
        assert full["pooled_rho"] == stored["pooled_rho"]
        assert full["pooled_95ci"] == stored["pooled_95ci"]
        assert full["tau2_fisher_z"] == stored["tau2_fisher_z"]
        assert chk["abs_diff"] == 0.0


def test_loso_rows_cover_all_drops():
    df, _companion = s08.loso_influence()
    # 2 estimands x 3 variables x 5 dropped sites.
    assert len(df) == 30
    assert set(df["k_sites"]) == {4}


def test_aggregate_panel_median_of_medians_and_inclusion():
    # One full 2x2 group (blocks 0, 1, 40, 41) and one lone block
    # (block 4) that must be excluded at k=2 (<2 constituents).
    rows = []
    vals = {0: 1.0, 1: 3.0, 40: 5.0, 41: 7.0, 4: 100.0}
    for b, v in vals.items():
        for d in ("2026-06-23", "2026-07-05"):
            rows.append({"site": "SX", "block_id": b, "date_radar": d,
                         "hv_db": v, "hh_db": v + 1, "rvi": v / 10,
                         "ndvi": v / 100})
    panel = pd.DataFrame(rows)
    agg = s08.aggregate_panel(panel, k=2)
    assert set(agg["block_id"]) == {0}
    got = agg.sort_values("date_radar")["hv_db"].tolist()
    assert got == [float(np.median([1.0, 3.0, 5.0, 7.0]))] * 2
