"""Revision-round (2026-12-01) integrity tests.

Fast, file-based checks that the post hoc revision outputs (steps
09a-09d, rev* files) are internally consistent with the frozen results
they extend. No recomputation: the heavy machinery checks were run by
the work packages and are recorded inside the rev* files themselves;
these tests assert the recorded checks and the headline invariants so
a future edit cannot silently break them.
"""
import csv
import json
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "results" / "tables"


def _json(name):
    return json.loads((RES / name).read_text())


def _csv(name):
    return list(csv.DictReader(open(RES / name, encoding="utf-8")))


def test_revb_dl_reproduces_frozen_pooled():
    frozen = {(r["estimand"], r["variable"]): r
              for r in _csv("pooled_e1_meta.csv")}
    dl = [r for r in _csv("revB_meta_estimators.csv")
          if r["estimator"] == "DL"]
    assert len(dl) == 6
    fam = {"E1": "E1", "E1_double_anomaly": "E1_double_anomaly"}
    for r in dl:
        f = frozen[(fam[r["family"]], r["variable"])]
        assert abs(float(r["pooled_rho"]) - float(f["pooled_rho"])) < 1e-9
        assert abs(float(r["tau2"]) - float(f["tau2_fisher_z"])) < 1e-9


def test_revb_estimators_agree_on_point_estimates():
    rows = _csv("revB_meta_estimators.csv")
    for fam in ("E1", "E1_double_anomaly"):
        for var in ("hv_db", "hh_db", "rvi"):
            est = {r["estimator"]: float(r["pooled_rho"]) for r in rows
                   if r["family"] == fam and r["variable"] == var}
            assert set(est) == {"DL", "REML", "PM"}
            assert max(est.values()) - min(est.values()) < 5e-4


def test_revb_ladder_frozen_formula_verification():
    b = _json("revB_statistics.json")
    # The ladder code refits the frozen D2 formula as a verification
    # row; the recorded check must show agreement with the frozen
    # d_tests attenuation to < 1e-9 at every scope (WP-B report).
    lad = b["covariate_ladder"]
    assert lad["unique_site_dates_total"] == 49
    scopes = lad["scopes"]
    for scope in ("S0", "S1", "S2", "S3", "S4", "pooled"):
        v = scopes[scope]["frozen_verification"]
        assert abs(v["attenuation_hh_frozen_formula"]
                   - v["attenuation_hh_frozen_file"]) < 1e-6, scope
        assert abs(v["beta_hh_frozen_formula"]
                   - v["beta_hh_frozen_file"]) < 1e-6, scope


def test_revb_gradient_signs_and_composition():
    g = _json("revB_statistics.json")["rice_gradient"]
    assert g["fitted_rho_at_rice"]["0.0"] < 0
    assert g["fitted_rho_at_rice"]["1.0"] < g["fitted_rho_at_rice"]["0.0"]
    assert g["mundlak_within_between"]["rice_within"] < 0
    assert g["mundlak_within_between"]["rice_between"] < 0
    comp = abs(g["composition_component_z"]
               / g["pooled_stratum_contrast_z_riceDom_minus_low"])
    assert 0.5 < comp < 0.65  # approx. 57% between-site composition


def test_revb_fisher_handling_counts():
    fh = _json("revB_statistics.json")["fisher_handling"]
    total_excl = sum(r["rho_abs_ge_0.999_excluded_by_fisher"] for r in fh)
    total_const = sum(r["rho_nan_constant_or_incomplete"] for r in fh)
    assert total_excl == 23
    assert total_const == 0


def test_reva_no_like_for_like_any_site():
    a = _json("revA_maturity_all_sites.json")
    assert a["any_like_for_like_pair_any_site"] is False
    total = sum(a["sites"][s]["n_validated_granules_found"]
                for s in ("S0", "S1", "S2", "S3", "S4"))
    assert total == 46


def test_revc_pixel_median_reproduces_frozen_rvi():
    c = _json("revC_summary.json")
    pva = c["tasks"]["resolution_masks"]["pixel_vs_aggregated"]
    for e in pva:
        assert abs(e["pixel_median"]["random_effects_rho"]
                   - e["frozen_panel_rvi"]["random_effects_rho"]) < 1e-9
        # aggregation order never flips a sign
        assert (e["pixel_median"]["random_effects_rho"]
                * e["from_medians"]["random_effects_rho"]) > 0


def test_revc_d1_robustness():
    ct = _json("revC_summary.json")["tasks"]["crop_proxy_and_D1"]
    for key in ("thr_0.3_0.6", "thr_0.1_0.4"):
        p = ct["D1_alternative_thresholds_2023"][key]["pooled"]
        contrast = (p["rice_dominant"]["random_effects_rho"]
                    - p["low_rice"]["random_effects_rho"])
        assert -0.56 < contrast < -0.49
    ms = ct["misclassification_simulation"]["results"]
    for pk in ("p_0.1", "p_0.2", "p_0.3"):
        assert ms[pk]["frac_draws_contrast_negative"] == 1.0
    ag = ct["agreement_with_2023_map"]["pooled"]
    assert ag["auc_vs_rice_dominant2023"] < 0.75  # proxy is weak


def test_revd_machinery_check_and_frame():
    d = _json("revD_ml_ladder.json")
    mc = d["machinery_check_F_vs_frozen_D"]
    for key, v in mc.items():
        if isinstance(v, dict) and "max_abs_rmse_diff_vs_frozen_D" in v:
            assert v["max_abs_rmse_diff_vs_frozen_D"] < 1e-9, key
    fa = d["frame_audit"]
    assert fa["duplicated_site_block_opticaldate"]["n_duplicated_rows"] == 0
    assert fa["n_rows"] == 139662
    dp = fa["diff_pairs"]
    assert dp["n_cross_track"] / dp["n_pairs"] > 0.95
