"""Frozen-plan governance tests (Analysis Plan v2.0, frozen 2026-12-01).

These tests pin the coverage-only geometry choices frozen in
docs/ANALYSIS_PLAN_V2.md so a later code edit cannot silently change
the confirmatory analysis set.
"""
import importlib.util
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, SRC / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_primary_tracks_match_frozen_plan():
    p05b = _load("panel05b", "05b_panel_audit.py")
    assert p05b.PRIMARY_TRACK == {
        "S0": "129_A", "S1": "129_A", "S2": "007_D",
        "S3": "129_A", "S4": "129_A"}


def test_primary_s1_geometry_match_frozen_plan():
    p05c = _load("pooled05c", "05c_pooled_analysis.py")
    assert p05c.PRIMARY_S1_ORBIT == {
        "S0": 58, "S1": 58, "S2": 58, "S3": 131, "S4": 58}
    for site, orbit in p05c.PRIMARY_S1_ORBIT.items():
        dates = p05c.s1_primary_geometry_dates(site)
        assert dates, f"{site}: no primary-geometry dates"
        assert all(p05c.s1_date_orbit(site, d) == orbit for d in dates)


def test_plan_document_is_frozen():
    plan = (SRC.parent / "docs" / "ANALYSIS_PLAN_V2.md").read_text()
    assert "FROZEN v2.0" in plan
    assert "DRAFT" not in plan.splitlines()[0]


def test_fisher_summary_handles_cross_site_duplicate_block_ids():
    """Regression (Workstream P): pooling per-block rhos across sites
    repeats block ids; fisher_summary must align ns positionally and
    must equal the summary of the same values under unique ids."""
    import numpy as np
    import pandas as pd
    p05b = _load("panel05b", "05b_panel_audit.py")
    rng = np.random.default_rng(0)
    rho = pd.Series(rng.uniform(-0.5, 0.9, 40),
                    index=[i % 20 for i in range(40)])  # duplicated ids
    n = pd.Series([10] * 40, index=rho.index)
    dup = p05b.fisher_summary(rho, n)
    rho_u = pd.Series(rho.to_numpy(), index=range(40))
    n_u = pd.Series(n.to_numpy(), index=range(40))
    uniq = p05b.fisher_summary(rho_u, n_u)
    assert dup["n_blocks"] == uniq["n_blocks"] == 40
    assert abs(dup["random_effects_rho"] - uniq["random_effects_rho"]) < 1e-12
    assert abs(dup["median_rho"] - uniq["median_rho"]) < 1e-12
