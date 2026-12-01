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
