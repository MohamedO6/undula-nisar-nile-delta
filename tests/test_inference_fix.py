"""Inference-fix (2026-12-01) integrity tests.

File-based checks for the two post hoc additions approved after the
Q1 revision: (1) the 6 km super-block sensitivity
(revB_superblock_6km.csv, src/10_superblock_6km.py) presented as the
conservative bound next to the frozen 2 km intervals, and (2) the
extended M4 ladder bootstrap (revB_ladder_bootstrap_convergence.json,
src/10_ladder_bootstrap_ext.py + src/10b_combine_ladder_bootstrap.py).
No recomputation of the heavy fits; the recorded distributions are
re-derived where they are stored.
"""
import csv
import json
from pathlib import Path

import numpy as np

RES = Path(__file__).resolve().parent.parent / "results" / "tables"


def _csv(name):
    return list(csv.DictReader(open(RES / name, encoding="utf-8")))


def _json(name):
    return json.loads((RES / name).read_text())


# ------------------------------------------------------------- 6 km
def test_superblock_6km_threshold_rule():
    rows = _csv("revB_superblock_6km.csv")
    assert len(rows) == 15  # 5 sites x 3 variables
    for r in rows:
        nsb = int(r["n_superblocks"])
        computed = r["computed"] == "True"
        assert computed == (nsb >= 10), r
        if computed:
            lo, hi = float(r["ci_lo"]), float(r["ci_hi"])
            med = float(r["median_rho"])
            assert lo < med < hi
            # no sign change: the interval stays on the median's side
            assert lo * hi > 0 and (lo > 0) == (med > 0)
        else:
            assert r["ci_lo"] == "" and "not computed" in r["note"]


def test_superblock_6km_s1_not_estimable():
    rows = [r for r in _csv("revB_superblock_6km.csv")
            if r["site"] == "S1"]
    assert len(rows) == 3
    for r in rows:
        assert r["computed"] == "False"
        assert int(r["n_superblocks"]) == 5  # only 5 of 16 cells
    for site in ("S0", "S2", "S3", "S4"):
        srows = [r for r in _csv("revB_superblock_6km.csv")
                 if r["site"] == site]
        assert all(r["computed"] == "True" for r in srows)
        assert all(int(r["n_superblocks"]) == 16 for r in srows)


def test_superblock_6km_wider_than_frozen_2km():
    sens = {(r["site"], r["variable"], int(r["superblock_km"])): r
            for r in _csv("revB_superblock_sens.csv")}
    for r in _csv("revB_superblock_6km.csv"):
        if r["computed"] != "True":
            continue
        w2 = float(sens[(r["site"], r["variable"], 2)]["ci_width"])
        assert float(r["ci_width"]) >= 1.1 * w2, r
        # medians identical to the 1/2/4 km sensitivity's medians
        assert abs(float(r["median_rho"])
                   - float(sens[(r["site"], r["variable"], 2)]
                           ["median_rho"])) < 1e-12


# ------------------------------------------------- extended bootstrap
def test_ladder_bootstrap_counts_and_seeds():
    conv = _json("revB_ladder_bootstrap_convergence.json")["scopes"]
    assert set(conv) == {"S0", "S1", "S2", "S3", "pooled"}  # no S4
    for scope, e in conv.items():
        assert e["n_ok"] >= 500, (scope, e["n_ok"])
        assert e["n_ok"] == len(e["attenuations"])
        for c in e["chunks"]:
            assert c["seed"] == 7 + 1009 * c["chunk"]
        for cp in ("100", "200", "300", "500"):
            assert cp in e["checkpoints"], (scope, cp)


def test_ladder_bootstrap_intervals_rederive():
    conv = _json("revB_ladder_bootstrap_convergence.json")["scopes"]
    for scope, e in conv.items():
        atts = np.array(e["attenuations"])
        lo, hi = np.percentile(atts, [2.5, 97.5])
        rec = e["attenuation_M4_hh_bootstrap_95ci"]
        assert abs(lo - rec[0]) < 1e-4 and abs(hi - rec[1]) < 1e-4
        cp = e["checkpoints"]["500"]
        lo5, hi5 = np.percentile(atts[:500], [2.5, 97.5])
        assert abs(lo5 - cp["ci"][0]) < 1e-4
        assert abs(hi5 - cp["ci"][1]) < 1e-4
        # convergence: final width within 25% of the 500-rep width
        assert abs(e["ci_width_final"] - cp["ci_width"]) \
            <= 0.25 * cp["ci_width"], scope


def test_ladder_point_estimates_untouched():
    # the extended run changes only bootstrap replicates, never the
    # ladder point estimates recorded by WP-B
    lad = {(r["scope"], r["step"]): r for r in _csv("revB_ladder.csv")}
    m4 = lad[("pooled", "M4_plus_HVxrice")]
    assert abs(float(m4["attenuation_hh_db_vs_M0"]) - 0.4358) < 1e-3
    m1 = lad[("pooled", "M1_plus_SMAP")]
    assert abs(float(m1["attenuation_hh_db_vs_M0"]) - 0.0292) < 1e-3
