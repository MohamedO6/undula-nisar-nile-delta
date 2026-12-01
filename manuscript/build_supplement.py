#!/usr/bin/env python3
"""Build the supplementary material for the Undula NISAR manuscript.

Every value is read from the results files in results/tables/
(plus, for Table S16 only, the superseded Landsat-mask S0 panel preserved
in git history at commit 21801c9). No analysis is performed here beyond
fold means of already-stored cross-validation folds (the same arithmetic
Workstream F used for main Table 5) and formatting. Tables S17-S19 are
the exception in kind, not in sourcing: they present the post-freeze
round-2 SENSITIVITY computations of src/08_sensitivity_round2.py
(leave-one-site-out pooled influence, the date-matching table, and the
1-2 km block-size sensitivity), read from that step's own results
files and labelled sensitivity wherever they appear.

Outputs: manuscript/tables/supp_*.csv, manuscript/supplementary.md,
manuscript/supplementary.docx (same Elsevier template as the manuscript).
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANU = ROOT / "manuscript"
TAB = MANU / "tables"
RES = ROOT / "results" / "tables"
SITES = ["S0", "S1", "S2", "S3", "S4"]
VARS = [("hv_db", "HV"), ("hh_db", "HH"), ("rvi", "RVI")]
STRATA = [("rice_dominant", "Rice-dominant (≥0.5)"), ("mixed", "Mixed (0.2–0.5)"),
          ("low_rice", "Low-rice (<0.2)")]


def load(name):
    return json.loads((RES / name).read_text())


def f3(x):
    return f"{x:.3f}"


def ci(c, digits=3):
    return f"[{c[0]:.{digits}f}, {c[1]:.{digits}f}]"


def write_csv(name, header, rows):
    path = TAB / name
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path


AUDITS = {s: load(f"panel_audit_{s}.json") for s in SITES}
DTESTS = {s: load(f"d_tests_{s}.json") for s in SITES}
DPOOL = load("d_tests_pooled.json")
PPOOL = load("pooled_panel.json")
ML = load("ml_benchmark.json")
PSUM = load("panel_summary.json")["results"][0]

TABLES = []  # (number, title/caption, csv filename, [notes])


def register(num, caption, csvname, notes=()):
    TABLES.append((num, caption, csvname, list(notes)))


# ---------------------------------------------------------------- S1 flow
rows = []
for s in SITES:
    fl = AUDITS[s]["analysis_set_flow"]
    rows.append([s, fl["gross_blocks_window"], fl["blocks_with_matched_dates"],
                 fl["blocks_cropland_ge50"], fl["blocks_crop_panel"],
                 fl["blocks_primary_panel_ge4dates"], fl["block_dates_primary"],
                 fl["dates_primary"]])
write_csv("supp_s1_flow.csv",
          ["Site", "Gross blocks in window", "Blocks with matched dates",
           "Blocks ≥50% cropland", "Crop-panel blocks",
           "Panel blocks (≥4 matched dates)", "Block-dates", "Dates"],
          rows)
register("S1",
         "Analysis-set flow per site: from the 1,600 gross 500 m blocks of "
         "each 20 × 20 km window to the eligible crop panel of the frozen "
         "analysis plan (≥50% WorldCover cropland, ≥50% of the block inside "
         "the common mask, ≥80% of in-mask pixels valid on ≥80% of matched "
         "dates, ≥4 matched dates). Source: panel_audit_S0–S4.json "
         "(analysis_set_flow).",
         "supp_s1_flow.csv")

# ------------------------------------------------- S2 E1 medians + boot CIs
rows = []
for s in SITES:
    for vk, vl in VARS:
        e = AUDITS[s][f"E1_{vk}"]
        rows.append([s, vl, e["n_blocks"], f3(e["median_rho"]),
                     ci(e["superblock_bootstrap_95ci_median"])])
write_csv("supp_s2_e1_median_ci.csv",
          ["Site", "Variable", "Blocks", "Median rho",
           "Super-block bootstrap 95% CI of median"], rows)
register("S2",
         "E1 within-block temporal association: per-site median of the "
         "per-block Spearman ρ with its 2 km super-block bootstrap 95% "
         "confidence interval (2,000 replicates, seed 20261130). The "
         "random-effects summaries of the same distributions are in main "
         "Table 2. Source: panel_audit_S0–S4.json (E1_*).",
         "supp_s2_e1_median_ci.csv")

# ------------------------------------------------------------------- S3 E3
rows = []
for s in SITES:
    for vk, vl in VARS:
        e = AUDITS[s][f"E3_{vk}"]
        rows.append([s, vl, f3(e["overall_median_rho"]),
                     f3(e["early"]["median_rho"]), f3(e["mid"]["median_rho"]),
                     f3(e["late"]["median_rho"])])
write_csv("supp_s3_e3.csv",
          ["Site", "Variable", "Overall median rho", "Early-season median rho",
           "Mid-season median rho", "Late-season median rho"], rows)
register("S3",
         "E3 between-block spatial association: median across dates of the "
         "per-date Spearman ρ between block backscatter and block NDVI, "
         "overall and by season third (early/mid/late; 3–4 dates each). "
         "Source: panel_audit_S0–S4.json (E3_*).",
         "supp_s3_e3.csv")

# ------------------------------------------------------------------- S4 E4
rows = []
for s in SITES:
    rows.append([s] + [f3(AUDITS[s][f"E4_{vk}"]) for vk, _ in VARS])
write_csv("supp_s4_e4.csv", ["Site", "HV", "HH", "RVI"], rows)
register("S4",
         "E4 first-difference association: pooled Spearman ρ between "
         "acquisition-to-acquisition changes in backscatter and in NDVI "
         "over all panel block-dates, per site. Reported as computed in the "
         "frozen results (no interval was stored for this descriptive "
         "estimand). Source: panel_audit_S0–S4.json (E4_*).",
         "supp_s4_e4.csv")

# ------------------------------------------------------- S5 double anomaly
rows = []
for s in SITES:
    for vk, vl in VARS:
        e = AUDITS[s][f"E1_double_anomaly_{vk}"]
        rows.append([s, vl, e["n_blocks"], f3(e["median_rho"]),
                     f3(e["random_effects_rho"]), ci(e["random_effects_95ci"]),
                     f3(e["pooled_anomaly_spearman"])])
write_csv("supp_s5_double_anomaly.csv",
          ["Site", "Variable", "Blocks", "Median rho", "Random-effects rho",
           "RE 95% CI", "Pooled anomaly rho (all block-dates)"], rows)
register("S5",
         "Double-anomaly estimand in full: per-block Spearman ρ after "
         "removing block means and site-date medians from both series. "
         "Pooled five-site random-effects values are in main Table 2. "
         "Source: panel_audit_S0–S4.json (E1_double_anomaly_*).",
         "supp_s5_double_anomaly.csv")

# ------------------------------------------------------------- S6 meta full
meta_rows = list(csv.DictReader(open(RES / "pooled_e1_meta.csv")))
rows = []
for r in meta_rows:
    est = "E1" if r["estimand"] == "E1" else "Double anomaly"
    vl = {"hv_db": "HV", "hh_db": "HH", "rvi": "RVI"}[r["variable"]]
    rows.append([est, vl, f3(float(r["pooled_rho"])),
                 ci([float(r["ci_lo"]), float(r["ci_hi"])]),
                 f3(float(r["tau2_fisher_z"])), f"{100*float(r['I2']):.1f}",
                 f"{float(r['cochran_Q']):.1f}", r["k_sites"]])
for est_key, est_label in [("pooled_E1_meta", "E1 (block-level sensitivity)"),
                           ("pooled_E1_double_anomaly_meta",
                            "Double anomaly (block-level sensitivity)")]:
    for vk, vl in VARS:
        e = PPOOL[est_key][f"{vk}_block_level_sensitivity"]
        rows.append([est_label, vl,
                     f"{f3(e['random_effects_rho'])} (n = {e['n_blocks']})",
                     ci(e["random_effects_95ci"]), f3(e["tau2_fisher_z"]),
                     "—", "—", "—"])
write_csv("supp_s6_meta.csv",
          ["Estimand", "Variable", "Pooled rho", "95% CI", "tau2 (Fisher z)",
           "I2 (%)", "Cochran Q", "k sites"], rows)
register("S6",
         "Pooled random-effects meta-analysis in full (DerSimonian–Laird, "
         "k = 5 sites), including the heterogeneity statistics I² and "
         "Cochran's Q, and the block-level sensitivity summaries over all "
         "blocks. I² saturates because within-site standard errors are very "
         "small (thousands of blocks per site); τ² is the interpretable "
         "heterogeneity scale. Sources: pooled_e1_meta.csv; pooled_panel.json.",
         "supp_s6_meta.csv")

# ------------------------------------------------------------------- S7 D1
rows = []
for s in SITES + ["Pooled"]:
    src = DPOOL if s == "Pooled" else DTESTS[s]
    d1 = src["D1_ratio_trajectories_by_stratum"]
    for sk, sl in STRATA:
        for vk, vl in [("rvi", "RVI"), ("hv_db", "HV"), ("hh_db", "HH")]:
            e = d1[sk][vk]
            rows.append([s, sl, vl, e["n_blocks"], f3(e["median_rho"]),
                         f3(e["random_effects_rho"]),
                         ci(e["random_effects_95ci"])])
write_csv("supp_s7_d1.csv",
          ["Site", "Rice stratum (2023 block rice share)", "Variable",
           "Blocks", "Median rho", "Random-effects rho", "RE 95% CI"], rows)
register("S7",
         "D1 in full: backscatter–NDVI association (E1 form) within block "
         "rice strata, per site and pooled, for RVI and for the HV and HH "
         "channels. Sources: d_tests_S0–S4.json and d_tests_pooled.json "
         "(D1_ratio_trajectories_by_stratum).",
         "supp_s7_d1.csv",
         notes=["Block-count note: d_tests_pooled.json also carries a "
                "stratum-level n_blocks field (885 / 1,049 / 1,543). That "
                "field belongs to the trajectory/D3 frame (the pooled D3 "
                "rice-block count is 885); the counts tabled here are the "
                "per-variable ρ-frame counts, which equal the sums of the "
                "per-site D1 counts."])

# ------------------------------------------------------------------- S8 D2
rows = []
for s in SITES + ["Pooled"]:
    src = DPOOL if s == "Pooled" else DTESTS[s]
    d2 = src["D2_moisture_attenuation"]
    hh, hv = d2["hh_db"], d2["hv_db"]
    rows.append([s, d2["n_block_dates"],
                 f3(hh["beta_unadjusted"]), f3(hh["beta_adjusted"]),
                 f3(hh["attenuation_frac"]),
                 ci(hh["attenuation_bootstrap_95ci"], 2),
                 f3(hv["beta_unadjusted"]), f3(hv["beta_adjusted"]),
                 f3(hv["attenuation_frac"]), hh["n_boot_ok"]])
write_csv("supp_s8_d2.csv",
          ["Site", "Block-dates", "HH beta unadjusted", "HH beta adjusted",
           "HH attenuation", "HH attenuation bootstrap 95% CI",
           "HV beta unadjusted", "HV beta adjusted", "HV attenuation",
           "Bootstrap replicates (n_boot_ok)"], rows)
register("S8",
         "D2 moisture attenuation in full: mixed-model NDVI ~ HV + HH "
         "(block random intercepts; statsmodels MixedLM), unadjusted and "
         "adjusted for SMAP soil moisture, antecedent precipitation, rice "
         "share and the HV × rice interaction (covariates with no "
         "within-season variation at a site are dropped from that site's "
         "adjusted fit). Attenuation = (β_unadj − β_adj)/β_unadj, "
         "bootstrapped over 2 km super-blocks. Sources: d_tests_S0–S4.json "
         "and d_tests_pooled.json (D2_moisture_attenuation).",
         "supp_s8_d2.csv",
         notes=["Attenuation ratios are unstable where the unadjusted "
                "coefficient is near zero: S4 HH (β_unadj ≈ 0.000) and S3 HV "
                "(β_unadj ≈ +0.001, attenuation −35.2) are reported for "
                "completeness and are not interpreted, mirroring the "
                "treatment of S4 in main Table 3. At S0 and S1 the HV "
                "coefficient changes sign on adjustment (attenuation 1.36 "
                "and 1.01); the frozen decision table's Row 2 does not "
                "condition on HV robustness."])

# ------------------------------------------------------------------- S9 D3
rows = []
for s in SITES + ["Pooled"]:
    src = DPOOL if s == "Pooled" else DTESTS[s]
    d3 = src["D3_flooding_window"]
    rows.append([s, d3["n_rice_blocks"], len(d3["window_dates"]),
                 f3(d3["mean_hh_excess_in_window_db"]),
                 f3(d3["mean_hh_excess_outside_db"]),
                 f3(d3["in_minus_out_db"]),
                 f3(d3["shift_-15d"]),
                 f3(d3["shift_+15d"])])
write_csv("supp_s9_d3.csv",
          ["Site", "Rice-dominant blocks", "Window dates",
           "HH excess in window (dB)", "HH excess outside (dB)",
           "In − out (dB)", "Shift −15 d (dB)", "Shift +15 d (dB)"], rows)
register("S9",
         "D3 flooding-window contrast in full: HH excess (residual after "
         "the pooled NDVI model) inside vs outside the Cyran-calendar "
         "flooding window in rice-dominant blocks, under the frozen window "
         "and ±15-day shifts. Sources: d_tests_S0–S4.json and "
         "d_tests_pooled.json (D3_flooding_window).",
         "supp_s9_d3.csv")

# ------------------------------------------------------------------ S10 D5
rows = []
for s in SITES:
    d5 = DTESTS[s]["D5_non_crop_controls"]
    for ctype in ["water", "urban"]:
        e = d5[ctype]
        if e.get("status") == "no_blocks":
            rows.append([s, ctype, 0, "—", "—", "—", "—", "no blocks"])
        else:
            e1 = e.get("rvi_ndvi_e1") or {}
            rng = e["rvi_regional_range"]
            rng_s = "—" if rng != rng else f3(rng)  # NaN for single block
            if e1.get("median_rho") is None:
                rows.append([s, ctype, e["n_blocks"], rng_s, "—", "—", "—",
                             "not estimable (single block)"])
            else:
                rows.append([s, ctype, e["n_blocks"], rng_s,
                             f3(e1["median_rho"]),
                             f3(e1["random_effects_rho"]),
                             ci(e1["random_effects_95ci"]),
                             "FAIL" if e["fail"] else "pass"])
write_csv("supp_s10_d5.csv",
          ["Site", "Control panel", "Blocks", "RVI regional range",
           "E1 RVI–NDVI median rho", "Random-effects rho", "RE 95% CI",
           "D5 verdict"], rows)
register("S10",
         "D5 non-crop control panels in full: RVI behaviour over "
         "water/aquaculture and urban blocks, which carry no crop "
         "phenology. A panel fails D5 if its RVI range or RVI–NDVI "
         "association mimics the crop-panel anomaly. Sources: "
         "d_tests_S0–S4.json (D5_non_crop_controls).",
         "supp_s10_d5.csv")

# ------------------------------------------------------------------ S11 D6
rows = []
for s in SITES + ["Pooled"]:
    src = DPOOL if s == "Pooled" else DTESTS[s]
    d6 = src["D6_wcm_term_shares"]
    for sk, sl in STRATA:
        for pk, pl in [("hv_lin", "HV"), ("hh_lin", "HH")]:
            e = d6[sk][pk]
            if e.get("status") != "fitted":
                rows.append([s, sl, pl, "not fitted", "", "", "", "", "", ""])
                continue
            a, b, c, d = e["params_ABCD"]
            rows.append([s, sl, pl, f3(e["peak_veg_share"]),
                         f3(e["peak_soil_share"]), f"{e['rmse']:.4f}",
                         f"{a:.2f}", f"{b:.3f}", f"{c:.3f}", f"{d:.2e}"])
write_csv("supp_s11_d6.csv",
          ["Site", "Rice stratum", "Polarisation", "Peak vegetation share",
           "Peak soil share", "Fit RMSE (linear)", "A", "B", "C", "D"], rows)
register("S11",
         "D6 water-cloud fits in full: fitted vegetation- and soil-term "
         "shares at peak season and the fitted parameters (A, B, C, D) of "
         "the Attema–Ulaby form, by site, rice stratum and polarisation. "
         "Sources: d_tests_S0–S4.json and d_tests_pooled.json "
         "(D6_wcm_term_shares).",
         "supp_s11_d6.csv",
         notes=["The A parameter sits at its upper bound (2.00) in most "
                "fits and D is effectively zero in several: the fits are "
                "weakly identified, as stated in the main text, and D6 is "
                "consistency evidence only."])

# ------------------------------------------------------- S12 decision checks
CHECKS = ["rvi_down_rice_only", "rvi_down_all_strata",
          "rvi_up_nonrice_down_rice", "d3_hh_excess_in_window",
          "d2_hh_attenuation_ge50", "d2_hh_attenuation_partial_20_50",
          "d2_hv_robust_lt20", "d6_soil_dominant", "d5_controls_fail"]
rows = []
for chk in CHECKS:
    row = [chk]
    for s in SITES:
        row.append(str(DTESTS[s]["decision_table"]["checks"][chk]).lower())
    row.append(str(DPOOL["decision_table"]["checks"][chk]).lower())
    rows.append(row)
concl = ["Conclusion (short form)"]
for s in SITES:
    concl.append(DTESTS[s]["decision_table"]["conclusion"].split(":")[0])
concl.append(DPOOL["decision_table"]["conclusion"].split(":")[0])
rows.append(concl)
write_csv("supp_s12_decision.csv",
          ["Decision-table check", "S0", "S1", "S2", "S3", "S4", "Pooled"],
          rows)
register("S12",
         "Decision-table check matrix: the nine pre-specified checks of "
         "the frozen D1–D6 decision table, per site and pooled, with the "
         "resulting conclusion. Row 2 matches at S0 and S1 only; no row "
         "matches pooled. Sources: d_tests_S0–S4.json and "
         "d_tests_pooled.json (decision_table).",
         "supp_s12_decision.csv")

# ------------------------------------------------------------- S13 full window
rows = []
for s in SITES:
    e = AUDITS[s]["sensitivity_full_window_E1_rvi"]
    rows.append([s, e["n_blocks"], f3(e["median_rho"]),
                 f3(e["random_effects_rho"]), ci(e["random_effects_95ci"]),
                 f3(e["tau2_fisher_z"])])
write_csv("supp_s13_full_window.csv",
          ["Site", "Blocks", "Median RVI rho", "Random-effects rho",
           "RE 95% CI", "tau2 (Fisher z)"], rows)
register("S13",
         "Full-window sensitivity: E1 RVI–NDVI association over all "
         "cropland blocks of each window (no common-mask panel "
         "restriction), per site. The RVI anomaly is not an artefact of "
         "the eligible-panel construction. Source: panel_audit_S0–S4.json "
         "(sensitivity_full_window_E1_rvi).",
         "supp_s13_full_window.csv")

# ------------------------------------------------------------------ S14 ML
ABL = [("A_s1_only", "A (Sentinel-1)"), ("B_nisar_only", "B (NISAR)"),
       ("C_s1_nisar", "C (S1 + NISAR)"), ("D_full", "D (C + confounders)")]
rows = []
for task, tl in [("ndvi_anomaly", "NDVI anomaly"),
                 ("d_ndvi", "NDVI first difference")]:
    sp = ML["tasks"][task]["spatial"]
    for model in ["ridge", "hgb"]:
        r = [tl, model.upper() if model == "hgb" else "Ridge"]
        for ak, _ in ABL:
            e = sp["ablations"][f"{ak}|{model}"]
            r += [f"{e['rmse_mean']:.4f}", f"{e['r2_mean']:.3f}"]
        d = sp["deltas"]
        r += [f"{d[f'C_minus_A|{model}']['delta_r2_mean']:+.3f}",
              f"{d[f'D_minus_C|{model}']['delta_r2_mean']:+.3f}"]
        rows.append(r)
write_csv("supp_s14_ml_spatial.csv",
          ["Target", "Model", "A RMSE", "A R2", "B RMSE", "B R2", "C RMSE",
           "C R2", "D RMSE", "D R2", "C − A delta R2", "D − C delta R2"],
          rows)
register("S14",
         "Machine-learning benchmark under the secondary spatially "
         "blocked cross-validation scheme (folds over 2 km super-blocks): "
         "fold-mean RMSE and R² per ablation, with the paired C − A and "
         "D − C ΔR². The primary leave-one-site-out results are in main "
         "Table 5. Source: ml_benchmark.json (tasks.*.spatial).",
         "supp_s14_ml_spatial.csv")

rows = []
for task, tl in [("ndvi_anomaly", "NDVI anomaly"),
                 ("d_ndvi", "NDVI first difference")]:
    lo = ML["tasks"][task]["loso"]["ablations"]
    for model in ["ridge", "hgb"]:
        A = {f["fold"]: f["r2"] for f in lo[f"A_s1_only|{model}"]["folds"]}
        C = {f["fold"]: f["r2"] for f in lo[f"C_s1_nisar|{model}"]["folds"]}
        rows.append([tl, model.upper() if model == "hgb" else "Ridge"] +
                    [f"{C[s] - A[s]:+.3f}" for s in SITES])
write_csv("supp_s14b_ml_loso_folds.csv",
          ["Target", "Model", "S0 held out", "S1 held out", "S2 held out",
           "S3 held out", "S4 held out"], rows)
register("S14b",
         "Leave-one-site-out benchmark, per-fold detail: C − A ΔR² (the "
         "change in held-out R² when NISAR features are added to the "
         "Sentinel-1 baseline) for each held-out site. For the "
         "NDVI-anomaly target with HGB the increment is positive in three "
         "of five folds (S0, S3, S4), as stated in the main text. Source: "
         "ml_benchmark.json (tasks.*.loso).",
         "supp_s14b_ml_loso_folds.csv")

# ------------------------------------------------------- S15 aggregation S0
rows = []
for vk, vl in [("hv_db", "HV"), ("hh_db", "HH")]:
    e = PSUM["variables"][vk]
    e1 = e["E1_per_block"]
    rows.append([vl, e1["n_blocks_with_rho"], f3(e1["median_rho_b"]),
                 f3(e1["fisher_z_mean_rho"]),
                 ci(e1["superblock_bootstrap_95ci_median"]),
                 f3(e["E2_regional_spearman"]),
                 f3(e["E4_first_difference_spearman"])])
for rk, rl in [("rvi_pixel_median", "RVI (median of per-pixel RVI)"),
               ("rvi_from_medians", "RVI (from block-median HH/HV)")]:
    e = PSUM["RVI"][rk]
    e1 = e["E1_per_block"]
    rows.append([rl, e1["n_blocks_with_rho"], f3(e1["median_rho_b"]),
                 f3(e1["fisher_z_mean_rho"]),
                 ci(e1["superblock_bootstrap_95ci_median"]),
                 f3(PSUM["RVI"]["regional_spearman_rvi_ndvi"]),
                 f3(e["E4_first_difference_spearman"])
                 if "E4_first_difference_spearman" in e else "—"])
write_csv("supp_s15_aggregation.csv",
          ["Variable", "Blocks with rho", "E1 median rho",
           "E1 Fisher-z mean rho", "E1 bootstrap 95% CI of median",
           "E2 regional rho", "E4 first-difference rho"], rows)
register("S15",
         "S0 base panel (all 1,600 window blocks, all processed tracks, "
         "step-05 panel) and the RVI aggregation-order comparison cited in "
         "main Section 4.3: the regional (E2) RVI–NDVI Spearman ρ is "
         "−0.952 under both aggregation orders (median of per-pixel RVI; "
         "RVI computed from block-median HH and HV). The E2 column for the "
         "two RVI rows is the shared regional value. Source: "
         "panel_summary.json.",
         "supp_s15_aggregation.csv")

# ------------------------------------------------------------- S16 Landsat S0
raw = subprocess.run(["git", "-C", str(ROOT), "show",
                      "21801c9:results/tables/panel_audit_S0.json"],
                     capture_output=True, text=True, check=True).stdout
interim = json.loads(raw)
rows = []
for vk, vl in VARS:
    e = interim[f"E1_{vk}"]
    da = interim[f"E1_double_anomaly_{vk}"]
    rows.append([vl, e["n_blocks"], f3(e["median_rho"]),
                 f3(e["random_effects_rho"]), ci(e["random_effects_95ci"]),
                 f3(da["random_effects_rho"]),
                 f3(interim[f"E4_{vk}"])])
write_csv("supp_s16_landsat.csv",
          ["Variable", "Blocks", "E1 median rho", "E1 random-effects rho",
           "RE 95% CI", "Double-anomaly RE rho", "E4 rho"], rows)
ifl = interim["analysis_set_flow"]
register("S16",
         "Provenance sensitivity: the S0 panel built on the interim "
         "Landsat-based common mask (269 crop-panel blocks, 2,690 "
         "block-dates, 10 dates; mask coverage 24.5% of the window), "
         "superseded by the final Sentinel-2-mask panel of the main text "
         "(1,468 blocks; 99.7% coverage). Headline patterns (HH > HV > 0; "
         "RVI strongly negative; D2 attenuation ≥50%, decision-table Row "
         "2) are unchanged between the two panels. Source: "
         "panel_audit_S0.json as preserved in git history at commit "
         "21801c9 (the interim results commit); the file is not part of "
         "the final results set.",
         "supp_s16_landsat.csv")

# ------------------------------------------------- S17 LOSO influence
_loso = list(csv.DictReader(open(RES / "loso_pooled_influence.csv",
                                 encoding="utf-8")))
rows = []
for est_label, est_name in (("E1", "E1"), ("E1_double_anomaly",
                                            "E1 double-anomaly")):
    for vk, vl in VARS:
        for s in SITES:
            r = next(x for x in _loso if x["estimand"] == est_label
                     and x["variable"] == vk and x["dropped_site"] == s)
            rows.append([est_name, vl, s, f3(float(r["pooled_rho"])),
                         ci([float(r["ci_lo"]), float(r["ci_hi"])]),
                         f3(float(r["tau2_fisher_z"])),
                         f"{float(r['I2']) * 100:.1f}%"])
write_csv("supp_s17_loso.csv",
          ["Estimand", "Variable", "Dropped site", "Pooled rho",
           "95% CI", "tau2 (Fisher z)", "I2"], rows)
register("S17",
         "Sensitivity (post-freeze): leave-one-site-out influence on "
         "the pooled random-effects estimates. The DerSimonian–Laird "
         "meta-analysis of main Table 2 is recomputed with step 05c's "
         "unchanged machinery on the per-site Fisher-z estimates of "
         "pooled_panel.json, dropping one site at a time (k = 4). "
         "With no site dropped the recomputation reproduces the frozen "
         "pooled estimates exactly (maximum absolute difference 0.0). "
         "Source: loso_pooled_influence.csv.",
         "supp_s17_loso.csv")

# ------------------------------------------------- S18 matching gaps
_gaps = load("matching_gaps_summary.json")["sites"]
rows = []
for s in SITES:
    g = _gaps[s]
    counts = "; ".join(f"{k} d: {v}" for k, v in
                       g["abs_gap_days"]["counts_by_abs_gap"].items())
    rows.append([s, g["primary_track"], g["n_primary_track_dates"],
                 g["n_matched"], g["n_unmatched"],
                 g["n_optical_dates_available"],
                 f"{g['abs_gap_days']['median']:.0f}",
                 f"{g['abs_gap_days']['max']:.0f}", counts])
write_csv("supp_s18_matching.csv",
          ["Site", "Primary track", "NISAR primary-track dates",
           "Matched", "Unmatched", "Optical dates available",
           "|gap| median (days)", "|gap| max (days)",
           "Matched pairs by |gap|"], rows)
register("S18",
         "Date matching under the frozen rule (nearest unused optical "
         "date within ±4 days; step 05 match_dates over all NISAR "
         "dates of the site, then restricted to the primary track). "
         "Every primary-track date at every site was matched (49 of "
         "49), and every NISAR date of every track was matched (113 "
         "of 113), so the table has no unmatched rows to explain; "
         "realised gaps never exceeded 2 days. Optical dates are the "
         "dates retained after step-02 processing; dates removed "
         "upstream never enter matching. Source: matching_gaps.csv / "
         "matching_gaps_summary.json.",
         "supp_s18_matching.csv")

# ------------------------------------------------- S19 block sizes
_bs = list(csv.DictReader(open(RES / "blocksize_sensitivity.csv",
                               encoding="utf-8")))
rows = []
for s in SITES:
    for size in (500, 1000, 2000):
        sel = {x["variable"]: x for x in _bs
               if x["site"] == s and int(x["block_size_m"]) == size}
        cells = []
        for vk, _vl in VARS:
            r = sel[vk]
            if r["random_effects_rho"] == "":
                cells.append("not estimable")
            else:
                cells.append(f3(float(r["random_effects_rho"])) + " "
                             + ci([float(r["ci_lo"]),
                                   float(r["ci_hi"])]))
        rows.append([s, f"{size} m",
                     sel["hv_db"]["n_blocks_aggregated"], *cells])
write_csv("supp_s19_blocksize.csv",
          ["Site", "Block size", "Blocks", "HV random-effects rho",
           "HH random-effects rho", "RVI random-effects rho"], rows)
register("S19",
         "Sensitivity (post-freeze): E1 within-block association at "
         "1 km and 2 km block sizes, against the frozen 500 m "
         "confirmatory rows. Coarse block medians are approximated by "
         "medians of constituent 500 m block medians: a coarse block "
         "enters when at least half of its constituent 500 m blocks "
         "are in the crop panel (≥2 of 4 at 1 km; ≥8 of 16 at 2 km), "
         "a coarse block-date is computed when at least half of its "
         "panel constituents contribute, and E1 then uses the "
         "identical per-block Spearman (≥4 dates) and Fisher-z "
         "random-effects summary as the confirmatory pipeline. No "
         "association changes sign at coarser aggregation; magnitudes "
         "are stable to slightly larger at four of five sites (S2 "
         "slightly weaker) and the RVI magnitude grows at every site. "
         "This within-block estimand therefore does not reproduce the "
         "pilot study's regional-correlation drop at coarser blocks "
         "(a different estimand: a single correlation of regional "
         "series). Exact 250 m block medians are not computable from "
         "the retained products, which store 500 m block medians "
         "only. Source: blocksize_sensitivity.csv.",
         "supp_s19_blocksize.csv")

# ---------------------------------------------------------------- assembly
INTRO = [
    "Supplementary material to: “Seasonal Agreement Between NISAR "
    "L-Band Backscatter and Optical Greenness in the Nile Delta: A "
    "Five-Site Panel Study.”",
    "All values in these tables are taken from the results files "
    "of the analysis repository (results/tables/), generated by the "
    "pre-specified pipeline of the frozen analysis plan; Table S16 is "
    "sourced from git history, as its caption states, and Tables "
    "S17–S19 present post-freeze sensitivity computations (step 08) "
    "from the stored summaries and panels, labelled sensitivity "
    "wherever they appear. Beyond those labelled sensitivity tables, "
    "no new analysis was performed for this supplement beyond fold "
    "means of already-stored cross-validation folds (the arithmetic "
    "used for main Table 5) and formatting.",
    "A note on tracks: confirmatory summaries were retained in the "
    "results files for each site's primary NISAR track only. The "
    "non-primary tracks (028_A at all sites; 007_D where it is not "
    "primary) enter the frozen results only through the S0 all-track "
    "base panel of Table S15. No per-track confirmatory table is "
    "presented, rather than reconstructed outside the frozen pipeline.",
]


def md_table(csvname):
    with open(TAB / csvname, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    out = ["| " + " | ".join(rows[0]) + " |",
           "|" + "---|" * len(rows[0])]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return out


md = ["# Supplementary Material", ""]
for p in INTRO:
    md += [p, ""]
for num, caption, csvname, notes in TABLES:
    md += [f"## Table {num}. {caption}", ""]
    md += md_table(csvname)
    md += [""]
    for n in notes:
        md += [f"*{n}*", ""]
(MANU / "supplementary.md").write_text("\n".join(md), encoding="utf-8")
print(f"supplementary.md written ({len(TABLES)} tables)")

# DOCX via the manuscript builder's machinery (same template/styles).
sys.path.insert(0, str(MANU))
import docx  # noqa: E402
from docx.shared import Pt  # noqa: E402
import build_manuscript as bm  # noqa: E402

doc = docx.Document(str(MANU / "style_reference_geotoknet.docx"))
bm.strip_template(doc)
p = doc.add_paragraph(style="Normal")
r = p.add_run("Supplementary Material")
r.bold = True
r.font.size = Pt(16)
p = doc.add_paragraph(style="Normal")
r = p.add_run("Seasonal Agreement Between NISAR L-Band Backscatter and "
              "Optical Greenness in the Nile Delta: A Five-Site Panel Study")
r.italic = True
for para in INTRO[1:]:
    bm.add_rich_para(doc, "Normal", para)
for num, caption, csvname, notes in TABLES:
    bm.add_table_from_csv(doc, TAB / csvname, f"Table {num}. {caption}")
    for n in notes:
        bm.add_rich_para(doc, "Normal", n)
doc.save(str(MANU / "supplementary.docx"))
print("supplementary.docx written")
