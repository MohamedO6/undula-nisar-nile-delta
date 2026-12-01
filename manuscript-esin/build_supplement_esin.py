#!/usr/bin/env python3
"""Build the ESIN (Earth Science Informatics) supplementary material.

This is the ESIN-aligned variant of manuscript/build_supplement.py: the
table computation is that script's, unchanged — every value is read
from the results files in results/tables/ (plus, for Table S16 only,
the superseded Landsat-mask S0 panel preserved in git history at
commit 21801c9), and no analysis is performed beyond fold means of
already-stored cross-validation folds (the same arithmetic Workstream
F used for main Table 5) and formatting. Tables S17-S19 present the
post-freeze round-2 SENSITIVITY computations of
src/08_sensitivity_round2.py, read from that step's own results files
and labelled sensitivity wherever they appear. The 37 tables and their
numbering are therefore identical to the master supplement (verified
below against the master's own CSVs and Markdown).

Only the front matter and the document machinery differ: the ESIN
title page (Mohamed's title, the full three-author block with
affiliations and e-mails) replaces the master version's front matter,
the document is built fresh with the ESIN manuscript's styles, and the
ESIN layout normalisation is applied (Times New Roman everywhere,
2.54 cm margins, all text black).

Outputs: manuscript-esin/supp_tables/supp_*.csv,
manuscript-esin/supplementary_esin.md,
manuscript-esin/supplementary_esin.docx. The master supplement in
manuscript/ is never touched.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANU = ROOT / "manuscript"
ESIN = ROOT / "manuscript-esin"
SUPTAB = ESIN / "supp_tables"
SUPTAB.mkdir(parents=True, exist_ok=True)
TAB = SUPTAB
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

# ============================================ Revision tables S20–S36
# Post hoc / sensitivity tables of the 2026-12-01 Q1 revision (Work
# Packages A–D; src/09a_maturity_all_sites.py, src/09b_statistics.py,
# src/09c_revision_wpc.py, src/09d_ml_ladder.py). All values are read
# from the rev* results files; every table is labelled post hoc.

REVB = load("revB_statistics.json")
REVC = load("revC_summary.json")
REVD = load("revD_ml_ladder.json")
REVA = load("revA_maturity_all_sites.json")
VARLBL = {"hv_db": "HV", "hh_db": "HH", "rvi": "RVI"}


def _rd(name):
    return list(csv.DictReader(open(RES / name, encoding="utf-8")))


# ------------------------------------------------- S20 Moran's I
rows = []
for r in _rd("revB_morans_i.csv"):
    rows.append([r["site"], VARLBL[r["variable"]],
                 f3(float(r["morans_I"])),
                 f"{float(r['perm_p_two_sided_approx']):.3f}",
                 r["n_blocks"]])
write_csv("supp_s20_morans.csv",
          ["Site", "Variable", "Moran's I", "Permutation p", "Blocks"],
          rows)
register("S20",
         "Post hoc (revision): spatial autocorrelation of the per-block "
         "E1 ρ fields (rook adjacency on the 40 × 40 block grid; 999 "
         "permutations, seed 20261130). Moran's I is 0.24–0.51 across "
         "sites and variables (all p = 0.001, the resolution floor). "
         "Empirical semivariograms of the ρ fields (revB_statistics.json) "
         "decay to ≈0.1 at 3–4 km, a practical range of roughly 4–6 km "
         "at S0–S3; at S4 correlation persists to 9 km, consistent with "
         "a smooth site-scale trend. Source: revB_morans_i.csv; "
         "src/09b_statistics.py.",
         "supp_s20_morans.csv")

# --------------------------------------- S21 super-block sensitivity
_sb = _rd("revB_superblock_sens.csv")
_sb6 = {(r["site"], r["variable"]): r
        for r in _rd("revB_superblock_6km.csv")}
rows = []
for s in SITES:
    for vk, vl in VARS:
        sel = {int(r["superblock_km"]): r for r in _sb
               if r["site"] == s and r["variable"] == vk}
        r6 = _sb6[(s, vk)]
        w6 = f3(float(r6["ci_width"])) if r6["computed"] == "True" \
            else "n.c."
        rows.append([s, vl, f3(float(sel[2]["median_rho"])),
                     f3(float(sel[1]["ci_width"])),
                     f3(float(sel[2]["ci_width"])),
                     f3(float(sel[4]["ci_width"])), w6])
write_csv("supp_s21_superblock.csv",
          ["Site", "Variable", "Median rho", "CI width, 1 km blocks",
           "CI width, 2 km blocks (frozen)", "CI width, 4 km blocks",
           "CI width, 6 km blocks"],
          rows)
register("S21",
         "Post hoc (revision): sensitivity of the E1 site-median "
         "bootstrap intervals to the super-block size (2,000 replicates, "
         "seed 20261130; only the resampling unit changes). Moving from "
         "1 km to 2 km widens intervals by a factor of ≈1.3–1.6 and "
         "from 2 km to 4 km by a further ≈1.3–1.9; no median changes "
         "sign at any block size. The S1 HV row is non-monotone "
         "(discreteness at 318 blocks). The 6 km column (12 x 12 "
         "blocks; src/10_superblock_6km.py) is computed only where a "
         "panel spans at least ten distinct 6 km super-blocks: S0, S2, "
         "S3 and S4 span all 16, while S1's 318 blocks occupy only "
         "five, so S1 stops at 4 km (n.c. = not computed). At 6 km the "
         "widths are ≈1.2–2.8 times the frozen 2 km widths. Source: "
         "revB_superblock_sens.csv; revB_superblock_6km.csv.",
         "supp_s21_superblock.csv")

# ------------------------------------------------- S22 LODO
rows = []
for r in _rd("revB_lodo.csv"):
    rows.append([r["site"], VARLBL[r["variable"]],
                 f3(float(r["base_RE_rho"])),
                 f3(float(r["max_abs_delta"])), r["influential_date"],
                 f"{float(r['delta_at_max']):+.3f}"])
write_csv("supp_s22_lodo.csv",
          ["Site", "Variable", "Base RE rho", "Max |delta rho|",
           "Most influential date dropped", "Delta at max"], rows)
register("S22",
         "Post hoc (revision): leave-one-date-out influence on the "
         "site E1 random-effects estimates. No single date is decisive: "
         "the largest movement anywhere is 0.099 (S2 RVI, dropping "
         "2026-07-20) and no estimate changes sign under any "
         "single-date deletion. Source: revB_lodo.csv.",
         "supp_s22_lodo.csv")

# ------------------------------------------------- S23 ESS
rows = []
for r in _rd("revB_ess.csv"):
    rows.append([r["site"], VARLBL[r["variable"]],
                 r["nominal_block_dates"],
                 f"{float(r['temporal_ESS_blocks_x_Teff']):,.0f}",
                 f"{float(r['spatial_eff_blocks_moran_adj']):,.0f}",
                 f"{float(r['combined_ESS_spatial_x_temporal']):,.0f}"])
write_csv("supp_s23_ess.csv",
          ["Site", "Variable", "Nominal block-dates", "Temporal ESS",
           "Spatial-effective blocks", "Combined ESS"], rows)
register("S23",
         "Post hoc (revision): effective sample sizes. Temporal ESS is "
         "the frozen AR(1) panel ESS (blocks × mean T_eff); the spatial "
         "step applies a Moran's-I design effect to the ρ field, "
         "n_eff = n(1 − I)/(1 + I); the combined column multiplies the "
         "two and is a conservative order of magnitude, not an exact "
         "count. A site panel's effective information is roughly an "
         "order of magnitude below its nominal block-date count. "
         "Source: revB_ess.csv.",
         "supp_s23_ess.csv")

# --------------------------------------- S24 meta-analysis estimators
_fam = {"E1": "E1", "E1_double_anomaly": "E1 double-anomaly",
        "DA": "E1 double-anomaly"}
rows = []
for r in _rd("revB_meta_estimators.csv"):
    rows.append([_fam[r["family"]], VARLBL[r["variable"]],
                 r["estimator"], f3(float(r["tau2"])),
                 f3(float(r["pooled_rho"])),
                 ci([float(r["ci_lo"]), float(r["ci_hi"])]),
                 ci([float(r["hk_lo"]), float(r["hk_hi"])]),
                 ci([float(r["pi_lo"]), float(r["pi_hi"])])])
write_csv("supp_s24_meta_estimators.csv",
          ["Estimand", "Variable", "tau2 estimator", "tau2",
           "Pooled rho", "Normal 95% CI", "Hartung-Knapp 95% CI",
           "95% prediction interval"], rows)
register("S24",
         "Post hoc (revision): pooled five-site estimates under "
         "DerSimonian-Laird (DL; the frozen estimator, reproduced "
         "exactly), REML and Paule-Mandel tau2, with Hartung-Knapp "
         "intervals (t on 4 df) and 95% prediction intervals. Pooled "
         "point estimates are identical to three decimals under all "
         "three estimators; only the RVI tau2 is estimator-sensitive "
         "(DL 0.84 vs REML/Paule-Mandel 0.49). The RVI prediction "
         "interval spans the attainable scale: the pooled RVI mean is "
         "not a transportable quantity. Source: "
         "revB_meta_estimators.csv.",
         "supp_s24_meta_estimators.csv")

# --------------------------------------- S25 continuous rice gradient
_g = REVB["rice_gradient"]
rows = []
for x in ("0.0", "0.25", "0.5", "0.75", "1.0"):
    rows.append(["Fitted rho (block-weighted)", f"rice share {x}",
                 f3(_g["fitted_rho_at_rice"][x]),
                 ci(_g["fitted_rho_ci"][x])])
for x in ("0.0", "0.25", "0.5", "0.75", "1.0"):
    rows.append(["Fitted rho (equal site weight)", f"rice share {x}",
                 f3(_g["fitted_rho_equal_site_weight"][x]), ""])
rows.append(["Model coefficient (z scale)", "rice",
             f3(_g["beta"]["rice"]), ci(_g["beta_boot_ci_2km_500rep"]["rice"])])
rows.append(["Model coefficient (z scale)", "rice^2",
             f3(_g["beta"]["rice2"]),
             ci(_g["beta_boot_ci_2km_500rep"]["rice2"])])
rows.append(["Within/between decomposition (z per unit rice)",
             "within-site", f3(_g["mundlak_within_between"]["rice_within"]), ""])
rows.append(["Within/between decomposition (z per unit rice)",
             "between-site",
             f3(_g["mundlak_within_between"]["rice_between"]), ""])
rows.append(["Pooled stratum contrast (z)", "rice-dominant minus low-rice",
             f3(_g["pooled_stratum_contrast_z_riceDom_minus_low"]), ""])
rows.append(["Pooled stratum contrast (z)", "mean within-site contrast",
             f3(_g["mean_within_site_stratum_contrast_z"]), ""])
rows.append(["Pooled stratum contrast (z)",
             "between-site composition component",
             f3(_g["composition_component_z"]), ""])
for s in SITES:
    rows.append(["Leave-one-site-out", f"drop {s}: fitted contrast "
                 "rice 0 to rice 1",
                 f3(_g["loso"][s]["fitted_rho_rice0_minus_rice1"]), ""])
write_csv("supp_s25_gradient.csv",
          ["Component", "Detail", "Estimate", "95% CI"], rows)
register("S25",
         "Post hoc (revision): the RVI-rice relationship modelled "
         "continuously. Fisher-z of the per-block RVI rho on 2023 rice "
         "share with a quadratic term and site fixed effects (5,731 "
         "blocks); intervals from a 2 km super-block bootstrap (500 "
         "replicates). The quadratic term is unresolved. About 57% of "
         "the pooled three-stratum contrast (-0.650 z) is the "
         "between-site composition component (-0.368 z); the "
         "within-site component is -0.282 z. All values are "
         "associations along a historical (2023) gradient, not "
         "effects of rice. Source: revB_statistics.json "
         "(rice_gradient).",
         "supp_s25_gradient.csv")

# --------------------------------------- S26 covariate ladder for D2
_steps = [("M0_unadjusted", "M0 unadjusted"),
          ("M1_plus_SMAP", "M1 + SMAP"),
          ("M2_plus_weather", "M2 + weather"),
          ("M3_plus_rice", "M3 + rice share"),
          ("M4_plus_HVxrice", "M4 + HV x rice")]
_lad = _rd("revB_ladder.csv")
rows = []
for scope in SITES + ["pooled"]:
    for sk, sl in _steps:
        r = next(x for x in _lad if x["scope"] == scope and x["step"] == sk)
        rows.append([scope, sl, r["n"], f"{float(r['beta_hh']):.4f}",
                     f"{float(r['delta_beta_hh_vs_M0']):+.4f}",
                     f"{float(r['attenuation_hh_db_vs_M0']):+.3f}",
                     f"{float(r['beta_hv']):.4f}",
                     f"{float(r['attenuation_hv_db_vs_M0']):+.3f}"])
write_csv("supp_s26_ladder.csv",
          ["Scope", "Step", "n block-dates", "beta_HH",
           "Delta beta_HH vs M0", "Attenuation HH", "beta_HV",
           "Attenuation HV"], rows)
_bc = REVB["covariate_ladder"]["bootstrap_convergence_M4_HH"]
_ext_path = RES / "revB_ladder_bootstrap_convergence.json"
if _ext_path.exists():
    _ext = json.loads(_ext_path.read_text())["scopes"]
    _ext_scopes = ["S0", "S1", "S2", "S3", "pooled"]
    _drift = max(
        abs(_ext[sc]["checkpoints"]["500"]["ci_width"]
            - _ext[sc]["ci_width_final"]) / _ext[sc]["ci_width_final"]
        for sc in _ext_scopes)
    _boot_note = (
        "Bootstrap (2 km super-blocks) for the M4 HH attenuation, "
        "extended run (post hoc inference fix, 2026-12-01; identical "
        "estimand and resampling unit to the original run, with "
        "seed-offset chunks combined; "
        "revB_ladder_bootstrap_convergence.json): " + "; ".join(
            f"{sc} {_ext[sc]['n_ok']} replicates, 95% CI "
            f"{ci(_ext[sc]['attenuation_M4_hh_bootstrap_95ci'], 3)}"
            for sc in _ext_scopes) + ". CI widths at the "
        "500-replicate checkpoint are within "
        f"{_drift * 100:.0f}% of the final widths at every scope "
        "(checkpoints at 100/200/300/500 replicates and the final "
        "count in the source file), demonstrating convergence "
        "rather than asserting it. S4 was not rerun: its interval "
        "from the "
        f"original run ({_bc['S4']['n_ok']} replicates, 95% CI "
        f"{ci(_bc['S4']['attenuation_M4_hh_bootstrap_95ci'], 3)}) is "
        "non-interpretable at any replicate count (near-zero "
        "denominator).")
else:
    _boot_note = ("Bootstrap (2 km super-blocks, seed 7) for the M4 HH "
                  "attenuation: " + "; ".join(
                      f"{sc} { _bc[sc]['n_ok']} replicates, 95% CI "
                      f"{ci(_bc[sc]['attenuation_M4_hh_bootstrap_95ci'], 3)}"
                      for sc in SITES + ["pooled"]) + ". Interval widths "
                  "are stable from approx. 25-50 replicates at every "
                  "interpretable scope; the 1,000-replicate target was "
                  "infeasible at approx. 10-12 s per replicate per site "
                  "(41 s pooled). S4's interval is non-interpretable at "
                  "any replicate count (near-zero denominator).")
_vif = REVB["covariate_ladder"]["vif_site_date_level"]
register("S26",
         "Post hoc (revision): sequential covariate ladder for D2 "
         "(MixedLM NDVI ~ HV + HH, block random intercepts). Steps "
         "M1-M4 share the SMAP-observed subsample, so the M0-to-M1 "
         "movement partly reflects the change of sample (pooled n "
         "53,386 to 32,451). The frozen adjusted model (M1 + "
         "precipitation + rice + interaction, without temperature), "
         "refitted in the same code, reproduces the frozen D2 "
         "attenuations exactly (S0 0.543, S1 0.670, S2 -1.485, S3 "
         "0.306, pooled 0.028); M4 differs from it only by the ERA5 "
         "temperature term. Attenuation ratios are non-interpretable "
         "where the unadjusted coefficient is near zero or changes "
         "sign: all S4 steps (beta_HH,unadj approx. 0), the S0 HV "
         "ratios (sign change) and the S3 HV ratios (beta_HV,unadj "
         "approx. 0). Site-date variance inflation factors: SMAP "
         f"{_vif['sm']:.2f}, precipitation {_vif['precip12']:.2f}, "
         f"temperature {_vif['t2m']:.2f}, day of year "
         f"{_vif['doy']:.2f}; SMAP-day-of-year correlation -0.76. "
         "Unique site-dates supporting the covariates: 49 in total "
         "(9-10 per site); SMAP is observed on 5/10, 6/10, 9/9, 6/10 "
         "and 4/10 NISAR dates at S0-S4. Source: revB_ladder.csv; "
         "revB_statistics.json (covariate_ladder); "
         "revB_ladder_bootstrap_convergence.json (extended "
         "bootstrap).",
         "supp_s26_ladder.csv",
         notes=[_boot_note])

# --------------------------------------- S27 benchmark tolerance
import ast as _ast
_tol = _rd("revC_benchmark_tolerance.csv")
rows = []
for s in SITES:
    for geo, gl in (("primary", "Primary geometry"),
                    ("all", "All dates (sensitivity)")):
        cells = [s, gl]
        for tol in (2, 4, 7):
            r = next(x for x in _tol if x["site"] == s
                     and x["geometry"] == geo
                     and int(x["tolerance_days"]) == tol)
            if r["status"] != "paired":
                cells.append("not estimable")
            else:
                civ = _ast.literal_eval(
                    r["paired_fisher_z_diff_bootstrap_95ci"])
                cells.append(
                    f"{float(r['paired_fisher_z_diff_mean']):+.3f} "
                    f"{ci(civ)} ({int(float(r['n_paired_blocks']))} blk)")
        rows.append(cells)
write_csv("supp_s27_tolerance.csv",
          ["Site", "Geometry", "+/-2 d", "+/-4 d (frozen)", "+/-7 d"],
          rows)
register("S27",
         "Post hoc (revision): paired NISAR-Sentinel-1 benchmark "
         "recomputed at optical matching tolerances of +/-2 and +/-7 "
         "days around the frozen +/-4 days (all tolerances reported; "
         "none selected). 28 of 30 site x geometry cells are "
         "identical across tolerances because realised gaps are at "
         "most 2 days; the exception is the S3 all-dates sensitivity, "
         "where greedy date reassignment moves the estimate from "
         "-0.019 (+/-2 d) through +0.042 (+/-4 d) to +0.245 (+/-7 d). "
         "The confirmatory primary-geometry estimates are completely "
         "tolerance-insensitive. Source: revC_benchmark_tolerance.csv.",
         "supp_s27_tolerance.csv")

# --------------------------------------- S28 NISAR-S1 time gaps
rows = []
for r in _rd("revC_nisar_s1_time_gaps.csv"):
    rows.append([r["site"],
                 "Primary geometry" if r["geometry"] == "primary"
                 else "All dates",
                 r["n_paired_block_dates"],
                 f"{float(r['abs_diff_days_median']):.0f}",
                 f"{float(r['abs_diff_days_p90']):.0f}",
                 f"{float(r['abs_diff_days_max']):.0f}",
                 f"{float(r['frac_same_day']) * 100:.0f}%",
                 f"{float(r['frac_abs_le2']) * 100:.0f}%"])
write_csv("supp_s28_time_gaps.csv",
          ["Site", "Geometry", "Paired block-dates",
           "Median |NISAR - S1| (days)", "p90 (days)", "Max (days)",
           "Same-day pairs", "Pairs within 2 days"], rows)
register("S28",
         "Post hoc (revision): realised NISAR-Sentinel-1 acquisition "
         "separations in the paired benchmark set (frozen +/-4 d "
         "tolerance, before the at-least-4-dates-per-block filter). "
         "The two sensors never share a calendar day; median "
         "separations are 1-3 days by site and geometry and the "
         "maximum anywhere is 3 days. Source: "
         "revC_nisar_s1_time_gaps.csv.",
         "supp_s28_time_gaps.csv")

# --------------------------------------- S29 RVI aggregation order
_pva = REVC["tasks"]["resolution_masks"]["pixel_vs_aggregated"]
rows = []
for e in _pva:
    rows.append([e["site"],
                 f3(e["pixel_median"]["random_effects_rho"]) + " "
                 + ci(e["pixel_median"]["random_effects_95ci"]),
                 f3(e["from_medians"]["random_effects_rho"]) + " "
                 + ci(e["from_medians"]["random_effects_95ci"]),
                 f"{e['delta_RE_pixel_minus_frommedians']:+.3f}"])
write_csv("supp_s29_rvi_aggregation.csv",
          ["Site", "Pixel-median RVI (primary) RE rho",
           "RVI-of-medians RE rho", "Delta (pixel - of-medians)"], rows)
register("S29",
         "Post hoc (revision): E1 RVI under the two aggregation "
         "orders, all sites. The headline panel RVI is the block "
         "median of per-pixel RVI computed from linear gamma0 (the "
         "pixel-median column reproduces the frozen panel values "
         "exactly); RVI computed instead from block-median gamma0 "
         "differs by at most 0.074 (S2) with no sign change at any "
         "site. Source: revC_summary.json (resolution_masks).",
         "supp_s29_rvi_aggregation.csv")

# --------------------------------------- S30 masks: retained/excluded
rows = []
for r in _rd("revC_retained_vs_excluded.csv"):
    rows.append([r["site"], r["n_retained"], r["n_excluded"],
                 f"{float(r['rice_share_retained_mean']):.3f}",
                 f"{float(r['rice_share_excluded_mean']):.3f}",
                 f"{float(r['cropland_retained']):.2f}",
                 f"{float(r['cropland_excluded']):.2f}",
                 f"{float(r['built_up_retained']):.2f}",
                 f"{float(r['built_up_excluded']):.2f}",
                 f"{float(r['water_retained']):.3f}",
                 f"{float(r['water_excluded']):.3f}"])
write_csv("supp_s30_retained_excluded.csv",
          ["Site", "Retained blocks", "Excluded blocks",
           "Rice share, retained", "Rice share, excluded",
           "Cropland, retained", "Cropland, excluded",
           "Built-up, retained", "Built-up, excluded",
           "Water, retained", "Water, excluded"], rows)
_elig = REVC["tasks"]["resolution_masks"]["eligibility_thresholds"]
_e40 = "; ".join(f"{s} { _elig['thr_0.4']['per_site'][s]['E1_rvi']['random_effects_rho']:+.3f}"
                 for s in SITES)
_e60 = "; ".join(f"{s} { _elig['thr_0.6']['per_site'][s]['E1_rvi']['random_effects_rho']:+.3f}"
                 for s in SITES)
_wc = REVC["tasks"]["resolution_masks"]["worldcover_static_mask_note"]
_wcs = "; ".join(
    f"{s} {_wc[s]['frac_blocks_builtup_or_water_ge10pct'] * 100:.1f}%"
    for s in SITES)
register("S30",
         "Post hoc (revision): retained (frozen crop panel) versus "
         "excluded blocks of each 1,600-block window (means over "
         "blocks; WorldCover 2021 shares and 2023 rice share). The "
         "eligibility pipeline retains rice-richer, crop-purer "
         "blocks; the contrast is sharpest at S1, where the "
         "22.6%-coverage common mask retains blocks of mean rice "
         "share 0.62 against 0.26 in the excluded, still "
         "69%-cropland remainder, so S1 estimates describe the "
         "window's cloud-free, rice-heavy subset. Source: "
         "revC_retained_vs_excluded.csv.",
         "supp_s30_retained_excluded.csv",
         notes=["Eligibility-threshold sensitivity (post hoc): site "
                "E1 RVI at a 40% cropland threshold: " + _e40 + "; at "
                "60%: " + _e60 + " (frozen 50%: S0 -0.717, S1 -0.567, "
                "S2 -0.232, S3 -0.660, S4 +0.677). Site values move by "
                "at most 0.014 and the pooled D1 contrast by at most "
                "0.02 (40%: -0.543; 60%: -0.508; frozen: -0.525).",
                "Static-mask caveat (post hoc): the fraction of panel "
                "blocks whose WorldCover-2021 composition includes at "
                "least 10% built-up or water (classes plausibly "
                "changed by 2026) is " + _wcs + " (S0-S4). Any "
                "post-2021 conversion inside such blocks dilutes, "
                "rather than reverses, the crop-panel associations."])

# --------------------------------------- S31 D1 robustness / 2026 proxy
_ct = REVC["tasks"]["crop_proxy_and_D1"]


def _d1row(label, d):
    p = d["pooled"]
    cells = [label]
    for st in ("rice_dominant", "mixed", "low_rice"):
        e = p[st]
        cells.append(f"{e['random_effects_rho']:+.3f} "
                     f"(n={e['n_blocks']})")
    dom = p["rice_dominant"]["random_effects_rho"]
    low = p["low_rice"]["random_effects_rho"]
    cells.append(f"{dom - low:+.3f}")
    return cells


rows = [_d1row("2023 map, thresholds 0.2/0.5 (frozen, recomputed)",
               _ct["D1_frozen_2023_thr_0.2_0.5_recomputed"]),
        _d1row("2023 map, thresholds 0.3/0.6",
               _ct["D1_alternative_thresholds_2023"]["thr_0.3_0.6"]),
        _d1row("2023 map, thresholds 0.1/0.4",
               _ct["D1_alternative_thresholds_2023"]["thr_0.1_0.4"]),
        _d1row("2026 rule-based proxy, thresholds 0.2/0.5",
               _ct["D1_proxy_thr_0.2_0.5"])]
_ms = _ct["misclassification_simulation"]["results"]
for pk, pl in (("p_0.1", "10%"), ("p_0.2", "20%"), ("p_0.3", "30%")):
    e = _ms[pk]
    rows.append([f"Simulated rotation/classification error {pl} "
                 "(200 draws)",
                 f"{e['rice_dominant_rho_median']:+.3f} (median)",
                 "-",
                 f"{e['low_rice_rho_median']:+.3f} (median)",
                 f"{e['contrast_median']:+.3f} "
                 f"{ci(e['contrast_p2.5_97.5'])}"])
write_csv("supp_s31_d1_robustness.csv",
          ["Stratifier / scenario", "Rice-dominant rho",
           "Mixed rho", "Low-rice rho", "Contrast (dominant - low)"],
          rows)
_ag = _ct["agreement_with_2023_map"]["pooled"]
register("S31",
         "Post hoc (revision): D1 RVI stratification under "
         "alternative stratifiers. The frozen gradient survives "
         "alternative thresholds (contrast -0.52 to -0.53) and "
         "simulated rotation/classification error (contrast negative "
         "in 200/200 draws at 10%, 20% and 30% error). The 2026 "
         "rule-based rice proxy (Sentinel-1 flooding + Sentinel-2 "
         "phenology features; NISAR excluded; calibrated on S0/S1 "
         "only) agrees weakly with the 2023 map (pooled AUC "
         f"{_ag['auc_vs_rice_dominant2023']:.2f}, Spearman "
         f"{_ag['spearman_proxy_vs_share2023']:.2f}; near zero at "
         "S4), its high class is far more inclusive than the 2023 "
         "rice-dominant class (3,339 vs 1,080 blocks) and its pooled "
         "contrast is inflated by its own NDVI-peak feature, so it "
         "is a directional consistency check, not independent "
         "evidence and not a relabelling of any block as 2026 rice. "
         "All rice-gradient statements remain statements about the "
         "historical 2023 gradient. Source: revC_summary.json "
         "(crop_proxy_and_D1).",
         "supp_s31_d1_robustness.csv")

# --------------------------------------- S32 S3/S4 subregions
_sr = REVC["tasks"]["subregions"]["S3_S4"]
rows = []
for site, keys in (("S3", ("west", "east")), ("S4", ("north", "south"))):
    for k in keys:
        kk = next(x for x in _sr[site] if x.startswith(k))
        e = _sr[site][kk]
        rows.append([site, kk.replace("_", " "),
                     str(e["n_blocks"]),
                     f"{e['mean_rice_share_2023']:.3f}",
                     f3(e["E1_rvi"]["random_effects_rho"]) + " "
                     + ci(e["E1_rvi"]["random_effects_95ci"])])
write_csv("supp_s32_subregions.csv",
          ["Site", "Subregion", "Blocks", "Mean 2023 rice share",
           "E1 RVI random-effects rho"], rows)
_sg = load("revC_soilgrids.json")["centres_0_30cm_pct"]
_soil = "; ".join(
    f"{s} clay {_sg[s]['clay']:.1f}%, sand {_sg[s]['sand']:.1f}%, "
    f"silt {_sg[s]['silt']:.1f}%"
    for s in ("S2", "S3", "S4") if _sg[s]["clay"] is not None)
register("S32",
         "Post hoc / exploratory (revision): subregion contrasts "
         "for the two exception sites. S3 split: block column < 20 "
         "(western, reclaimed-fringe side) vs >= 20 (eastern, "
         "old-alluvial side) - a crude geographic proxy for the "
         "design's soil crossing. S4 split: block row < 20 (northern, "
         "Quesna side) vs >= 20 (southern, Shibin El Kom side). The "
         "RVI association is equally negative in both S3 halves and "
         "equally positive in both S4 halves: neither exception is a "
         "subregional artefact. Source: revC_summary.json "
         "(subregions).",
         "supp_s32_subregions.csv",
         notes=["SoilGrids 2.0 centre values (0-30 cm, modelled 250 m "
                "product, not field measurement): " + _soil + ". S0's "
                "centre is a SoilGrids no-data pixel and S1 could not "
                "be obtained (API timeouts); a single centre pixel "
                "cannot characterise a 20 x 20 km window. Elevation "
                "(Copernicus DEM via Open-Meteo): S2 -1 to 2 m, "
                "S3 1-4 m, S4 10-17 m (revC_soil_elevation.json).",
                "S4's 56 historically rice-dominant blocks are "
                "concentrated in the window's north-east (centroid "
                "row 14.7, col 31.6, vs 18.8/18.3 for the remaining "
                "panel) and are ordinary cropland (WorldCover "
                "cropland 0.89, built-up 0.03, water approx. 0), not "
                "water or urban contamination."])

# --------------------------------------- S33 ML ladder A-H (LOSO)
_steplbl = {"A": "A Sentinel-1", "B": "B NISAR",
            "C": "C S1 + NISAR", "D": "D S1 + env",
            "E": "E NISAR + env", "F": "F S1 + NISAR + env",
            "G": "G env only", "H": "H DOY only"}
rows = []
for scheme, tl in (("loso_full_anomaly", "NDVI anomaly (retrospective)"),
                   ("loso_full_diff", "First differences")):
    res = REVD["results"][scheme]
    for model in ("ridge", "hgb"):
        for sk in sorted(res["steps"]):
            if not sk.endswith("|" + model):
                continue
            st = res["steps"][sk]
            rows.append([tl, model, "Step",
                         _steplbl[sk.split("_")[0][0]],
                         f"{st['rmse_mean']:.4f}",
                         f"{st['mae_mean']:.4f}",
                         f"{st['r2_mean']:.3f}"])
        for ck, cv in sorted(res["contrasts"].items()):
            if not ck.endswith("|" + model):
                continue
            pf = cv["per_fold"]
            rows.append([tl, model, "Contrast",
                         ck.split("|")[0].replace("_minus_", " - "),
                         f"{sum(f['delta_rmse'] for f in pf) / len(pf):+.4f}",
                         f"{sum(f['delta_mae'] for f in pf) / len(pf):+.4f}",
                         f"{sum(f['delta_r2'] for f in pf) / len(pf):+.3f}"])
write_csv("supp_s33_ml_ladder.csv",
          ["Task", "Model", "Kind", "Step / contrast",
           "RMSE / delta RMSE", "MAE / delta MAE", "R2 / delta R2"],
          rows)
register("S33",
         "Post hoc expansion (revision) of the pre-specified ML "
         "ladder: leave-one-site-out means over the five folds on "
         "the full multi-track frame (139,662 block-dates). Steps "
         "A-D and LOSO evaluation were pre-specified (in the "
         "expanded naming the pre-specified full model D of the main "
         "text is step F); steps E, G, H and the F - D contrast are "
         "post hoc. Step F reproduces the frozen full-model LOSO "
         "metrics to machine precision (max |delta RMSE| "
         "3.7e-14 ridge, 0.0 HGB) - the machinery check. The anomaly "
         "target is retrospective (Section 3.5 of the main text). "
         "Source: revD_ml_ladder.json.",
         "supp_s33_ml_ladder.csv")

# --------------------------------------- S34 ML per-held-out-site
rows = []
for scheme, tl in (("loso_full_anomaly", "NDVI anomaly (retrospective)"),
                   ("loso_full_diff", "First differences")):
    res = REVD["results"][scheme]
    for model in ("ridge", "hgb"):
        for sk in sorted(res["steps"]):
            if not sk.endswith("|" + model):
                continue
            for fo in res["steps"][sk]["folds"]:
                rows.append([tl, model, _steplbl[sk.split("_")[0][0]],
                             fo["fold"], str(fo["n_test"]),
                             f"{fo['rmse']:.4f}", f"{fo['mae']:.4f}",
                             f"{fo['r2']:.3f}"])
write_csv("supp_s34_ml_persite.csv",
          ["Task", "Model", "Step", "Held-out site", "n test",
           "RMSE", "MAE", "R2"], rows)
register("S34",
         "Post hoc expansion (revision): per-held-out-site metrics "
         "for the ladder of Table S33 (leave-one-site-out, full "
         "frame). The F - D anomaly contrast reverses sign at S1 "
         "under HGB; the environmental steps (D - A, F - C) are "
         "consistent across sites. Source: revD_ml_ladder.json.",
         "supp_s34_ml_persite.csv")

# --------------------------------------- S35 ML frame/holdout senses
rows = []
for scheme, sl in (("loso_primarytrack_anomaly",
                    "Primary-track frame, anomaly"),
                   ("loso_primarytrack_diff",
                    "Primary-track frame, differences"),
                   ("temporal_anomaly", "Temporal holdout, anomaly"),
                   ("temporal_diff", "Temporal holdout, differences")):
    res = REVD["results"][scheme]
    for model in ("ridge", "hgb"):
        for sk in sorted(res["steps"]):
            if not sk.endswith("|" + model):
                continue
            st = res["steps"][sk]
            rows.append([sl, model, "Step",
                         _steplbl[sk.split("_")[0][0]],
                         f"{st['rmse_mean']:.4f}",
                         f"{st['mae_mean']:.4f}",
                         f"{st['r2_mean']:.3f}"])
        for ck, cv in sorted(res["contrasts"].items()):
            if not ck.endswith("|" + model):
                continue
            pf = cv["per_fold"]
            rows.append([sl, model, "Contrast",
                         ck.split("|")[0].replace("_minus_", " - "),
                         f"{sum(f['delta_rmse'] for f in pf) / len(pf):+.4f}",
                         f"{sum(f['delta_mae'] for f in pf) / len(pf):+.4f}",
                         f"{sum(f['delta_r2'] for f in pf) / len(pf):+.3f}"])
write_csv("supp_s35_ml_sensitivities.csv",
          ["Scheme", "Model", "Kind", "Step / contrast",
           "RMSE / delta RMSE", "MAE / delta MAE", "R2 / delta R2"],
          rows)
register("S35",
         "Post hoc (revision): ML sensitivity schemes. "
         "Primary-track frame (62,681 block-dates; anomaly "
         "recomputed on the primary-track series): the F - D "
         "increment shrinks further toward zero, so multi-track "
         "pooling did not create the (null) headline. Its "
         "difference task is a different task (12-day same-track "
         "pairs vs 2-3-day cross-track pairs; 96.3% of pooled-frame "
         "difference pairs cross tracks) and is not comparable as a "
         "pure de-duplication contrast. Temporal holdout (train on "
         "the first approx. 70% of dates per site, test on the "
         "rest, site held in): for first differences - the target "
         "free of the retrospective-centring caveat - every step is "
         "at or below R2 = 0 on the late-season test period; "
         "anomaly-target temporal values are contaminated by the "
         "retrospective centring and are reported only for "
         "completeness. Source: revD_ml_ladder.json.",
         "supp_s35_ml_sensitivities.csv")

# --------------------------------------- S36 maturity, all sites
rows = []
for s in SITES:
    e = REVA["sites"][s]
    gr = e["validated_granules"]
    rows.append([s, str(e["n_validated_granules_found"]),
                 ", ".join(e["validated_crids"]),
                 min(g["date"] for g in gr),
                 ", ".join(sorted(set(g["track"] for g in gr))),
                 "No"])
write_csv("supp_s36_maturity.csv",
          ["Site", "Validated granules found", "CRID",
           "Earliest Validated date", "Validated tracks",
           "Like-for-like pair with a processed Provisional granule"],
          rows)
register("S36",
         "Post hoc extension (revision) of the frozen S0 maturity "
         "check to all five sites: NISAR_L2_GCOV_V1 (Validated, "
         "CRID P05036) searched over each site window, 1 June to "
         "30 November 2026 (earthaccess, search only). No Validated "
         "granule shares track and date with any processed "
         "Provisional granule at any site: all 46 Validated "
         "granules are dated on or after 24 October 2026, after the "
         "last processed Provisional acquisition at every site. "
         "Source: revA_maturity_all_sites.json; "
         "src/09a_maturity_all_sites.py.",
         "supp_s36_maturity.csv")

# ---------------------------------------------------------------- assembly
INTRO = [
    "Supplementary material to: “When Radar Greenness Diverges from "
    "Optical Greenness: Early NISAR L-Band Observations over "
    "Irrigated Croplands in the Nile Delta.”",
    "All values in these tables are taken from the results files "
    "of the analysis repository (results/tables/), generated by the "
    "pre-specified pipeline of the frozen analysis plan; Table S16 is "
    "sourced from git history, as its caption states, and Tables "
    "S17–S19 present post-freeze sensitivity computations (step 08) "
    "from the stored summaries and panels, labelled sensitivity "
    "wherever they appear. Tables S20–S36 present the post hoc "
    "analyses of the 2026-12-01 revision (steps 09a–09d), each "
    "labelled post hoc in its caption and sourced from the rev* "
    "results files; none of them alters any frozen result, and the "
    "frozen decision-table application of the main text is "
    "unchanged. Beyond those labelled sensitivity tables, "
    "no new analysis was performed for this supplement beyond fold "
    "means of already-stored cross-validation folds (the arithmetic "
    "used for main Table 5) and formatting.",
    "A note on tracks: confirmatory summaries were retained in the "
    "results files for each site's primary NISAR track only. The "
    "non-primary tracks (028_A at S0, S1, S2 and S4 — no 028_A "
    "granule covers the S3 window; 007_D where it is not "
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


# ---------------------------------------------------------------------------
# ESIN emission. The TABLES registry, the INTRO provenance text and the
# CSVs are the master supplement's own; what follows only re-fronts and
# re-renders them for the ESIN submission package.
# ---------------------------------------------------------------------------

import importlib.util  # noqa: E402
import re  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "esin_build", ESIN / "build_manuscript_esin.py")
be = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(be)

TITLE = be.TITLE
AUTHORS = be.AUTHORS
AFFILIATIONS = be.AFFILIATIONS
CORRESPONDING = be.CORRESPONDING

md = ["# Supplementary Material", ""]
md += [f"## {TITLE}", ""]
md.append(", ".join(f"{name}<sup>{aff}</sup>"
                    for name, aff, _e in AUTHORS))
md += [""]
for num in sorted(AFFILIATIONS):
    md += [f"<sup>{num}</sup>{AFFILIATIONS[num]}", ""]
md += [f"Corresponding author: {CORRESPONDING}", ""]
md += ["E-mail addresses: " + "; ".join(
    f"{email} ({name})" for name, _a, email in AUTHORS), ""]
for p in INTRO:
    md += [p, ""]
for num, caption, csvname, notes in TABLES:
    md += [f"## Table {num}. {caption}", ""]
    md += md_table(csvname)
    md += [""]
    for n in notes:
        md += [f"*{n}*", ""]
(ESIN / "supplementary_esin.md").write_text("\n".join(md), encoding="utf-8")
print(f"supplementary_esin.md written ({len(TABLES)} tables)")

# DOCX: fresh document, ESIN manuscript styles, ESIN layout fix.
import docx  # noqa: E402
from docx.shared import Pt  # noqa: E402


def add_table_supp_esin(doc, csv_path, caption_text):
    """ESIN-style table: bold 'Table Sx' caption lead, Table Grid,
    8.5 pt cells, bold header row (mirrors add_table_esin of the ESIN
    manuscript build, with the supplement's S-numbering)."""
    cap = doc.add_paragraph()
    m = re.match(r"(Table S\d+[a-z]?)\.\s+(.*)", caption_text, flags=re.S)
    if m:
        r = cap.add_run(m.group(1))
        r.bold = True
        cap.add_run(" ")
        cap.add_run(m.group(2))
    else:
        cap.add_run(caption_text)
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    tbl = doc.add_table(rows=len(rows), cols=len(rows[0]))
    tbl.style = doc.styles["Table Grid"]
    tbl.autofit = True
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.rows[ri].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            if ri == 0:
                r.bold = True
    return tbl


doc = docx.Document()
be._setup_styles(doc)

p = doc.add_paragraph()
r = p.add_run("Supplementary Material")
r.bold = True
r.font.size = Pt(16)

p = doc.add_paragraph()
r = p.add_run(TITLE)
r.bold = True
r.font.size = Pt(14)

# Author block, mirroring the ESIN manuscript's title page
p = doc.add_paragraph()
for i, (name, aff, _email) in enumerate(AUTHORS):
    if i:
        p.add_run(", ")
    p.add_run(name)
    r = p.add_run(aff)
    r.font.superscript = True

for num in sorted(AFFILIATIONS):
    p = doc.add_paragraph()
    r = p.add_run(num)
    r.font.superscript = True
    p.add_run(AFFILIATIONS[num])

p = doc.add_paragraph()
r = p.add_run("Corresponding author: ")
r.bold = True
p.add_run(CORRESPONDING)
p = doc.add_paragraph()
r = p.add_run("E-mail addresses: ")
r.bold = True
p.add_run("; ".join(f"{email} ({name})" for name, _a, email in AUTHORS))

for para in INTRO:
    doc.add_paragraph(para)
for num, caption, csvname, notes in TABLES:
    add_table_supp_esin(doc, TAB / csvname, f"Table {num}. {caption}")
    for n in notes:
        doc.add_paragraph(n)

cp = doc.core_properties
cp.title = TITLE
cp.author = "; ".join(a[0] for a in AUTHORS)
docx_path = ESIN / "supplementary_esin.docx"
doc.save(str(docx_path))
be._apply_layout_fix(docx_path)
print("supplementary_esin.docx written")


# ---------------------------------------------------------------------------
# Strict-black pass. The ESIN layout fix exempts Hyperlink-style blues
# (for documents whose DOI references are live links). This supplement
# contains no w:hyperlink elements at all, so any blue carried by the
# default template's unused Hyperlink character style is blackened too:
# every text colour in the package ends up 000000.
# ---------------------------------------------------------------------------

import shutil  # noqa: E402
import tempfile  # noqa: E402
import zipfile  # noqa: E402

from lxml import etree as _etree  # noqa: E402


def _force_style_colors_black(docx_path):
    docx_path = Path(docx_path)
    src = zipfile.ZipFile(docx_path)
    tmp = tempfile.NamedTemporaryFile(suffix=".docx", delete=False,
                                      dir=str(docx_path.parent))
    tmp_path = Path(tmp.name)
    tmp.close()
    with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as out:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename in ("word/styles.xml",
                                 "word/stylesWithEffects.xml"):
                root = _etree.fromstring(data)
                for c in root.iter(be._wq("color")):
                    be._blacken_color_el(c)
                data = _etree.tostring(root, xml_declaration=True,
                                       encoding="UTF-8", standalone=True)
            out.writestr(item, data)
    src.close()
    shutil.move(str(tmp_path), str(docx_path))


_force_style_colors_black(docx_path)


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

def verify():
    issues = []
    if len(TABLES) != 37:
        issues.append(f"table count != 37: {len(TABLES)}")
    # The regenerated CSVs must be byte-identical to the master
    # supplement's, proving identical table content.
    for _num, _cap, csvname, _notes in TABLES:
        if (TAB / csvname).read_bytes() != \
                (MANU / "tables" / csvname).read_bytes():
            issues.append(f"CSV differs from master: {csvname}")
    md_text = (ESIN / "supplementary_esin.md").read_text(encoding="utf-8")
    if md_text.count("## Table ") != len(TABLES):
        issues.append("md table heading count != table count")
    # The table portion of the md must match the master supplement's.
    master_md = (MANU / "supplementary.md").read_text(encoding="utf-8")
    if md_text[md_text.index("## Table "):] != \
            master_md[master_md.index("## Table "):]:
        issues.append("md table portion differs from master supplement")
    z = zipfile.ZipFile(docx_path)
    xml = z.read("word/document.xml").decode("utf-8")
    n_tbl = xml.count("<w:tbl>")
    if n_tbl != len(TABLES):
        issues.append(f"docx w:tbl != {len(TABLES)}: {n_tbl}")
    if "<w:hyperlink" in xml:
        issues.append("unexpected w:hyperlink in supplement docx")
    issues.extend(be._layout_issues(z))
    # Strict colour check across all three text parts.
    colors = set()
    for part in ("word/document.xml", "word/styles.xml",
                 "word/stylesWithEffects.xml"):
        if part in z.namelist():
            root = _etree.fromstring(z.read(part))
            for c in root.iter(be._wq("color")):
                colors.add(c.get(be._wq("val")))
    if colors - {"000000", "auto"}:
        issues.append(f"non-black colours present: {sorted(colors)}")
    for name, _a, email in AUTHORS:
        if name not in xml or email not in xml:
            issues.append(f"author block incomplete in docx: {name}")
        if name not in md_text or email not in md_text:
            issues.append(f"author block incomplete in md: {name}")
    if "[Co-authors to be added]" in xml or \
            "[Co-authors to be added]" in md_text:
        issues.append("co-author placeholder present")
    print(f"docx tables (w:tbl): {n_tbl}; colours: {sorted(colors)}")
    print("issues:", issues if issues else "none")
    return issues


_issues = verify()
if _issues:
    raise SystemExit(f"Verification failed: {_issues}")
print("ESIN supplement build verified")
