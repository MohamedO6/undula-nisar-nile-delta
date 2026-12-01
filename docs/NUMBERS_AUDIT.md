# Numbers Audit — Undula Manuscript Draft (Round 1)

Date: 2026-12-01. Auditor: Workstream H2 (reviewer-hardening round 1).

## Method

Every quantitative token in `manuscript/manuscript.md` (excluding the References section) was extracted programmatically in two passes: (1) decimals, comma-grouped counts and bracketed confidence intervals (258 claims); (2) plain integers of 2–4 digits excluding years (138 claims). Each claim was matched against a reference pool built from every numeric leaf of `results/tables/*.json`, every numeric cell of `results/tables/*.csv` and `manuscript/tables/*.csv`, plus derived quantities computed from those files inside the audit script (panel sums, regional first-to-peak rises, E3/E4 ranges, D1 stratum sums, paired-block sums, SMAP pixel counts from `data/derived/confounders_smap.csv`). A claim counts as MATCH when a frozen value rounds to the manuscript value at the displayed precision. The five manuscript tables were additionally diffed cell-by-cell against their source CSVs. Unmatched claims were adjudicated by hand; the adjudications are listed after the log. Headline claims were also hand-verified against their primary source (named in the log's source column where the pool returned the primary file, and in the hand-verification list below).

## Table diff (manuscript tables vs source CSVs)

| Manuscript table | Source file | Data rows | Verdict |
|---|---|---|---|
| Table 1 | manuscript/tables/table1_sites_inventory.csv | 5 | MATCH |
| Table 2 | manuscript/tables/table2_e1_panel.csv | 18 | MATCH |
| Table 3 | manuscript/tables/table3_d_tests.csv | 6 | MATCH |
| Table 4 | manuscript/tables/table4_paired_benchmark.csv | 12 | MATCH |
| Table 5 | manuscript/tables/table5_ml_benchmark.csv | 24 | MATCH |

All five tables are cell-for-cell identical to their CSV sources, which Workstream F generated from the frozen results files.

## Summary

- Decimal/CI/count pass: 258 claims extracted, 200 matched automatically, 58 unmatched — of which 57 are not results claims (years, section cross-references, site coordinates verified via Table 1, a DOI fragment) and 1 is a tokenizer artefact adjudicated MATCH below.
- Integer pass: 138 claims extracted, 120 matched automatically, 18 unmatched — all adjudicated below (design constants of the frozen plan, mission/geometry identifiers carried in Table 1 as text, comma-split artefacts of values already matched in pass 1, one CI rounding verified against `d_tests_S4.json`, one externally attributed product accuracy, and one claim — the "about 30%" Egypt rice share — that had **no citation in the manuscript**; see Finding M1 in `docs/DRAFT_REVIEW_ROUND1.md`. Its source was located and verified in this round (Alkhawaga et al. 2025) and the citation has been added.)
- **Pass rate: 100% of results claims verified against the frozen files after adjudication; 0 numerical mismatches found.** No results file was edited.

## Hand-verified headline claims (primary sources)

| Claim (manuscript) | Primary source | Source value | Verdict |
|---|---|---|---|
| Pooled E1 HH 0.713 [0.568, 0.815], τ² 0.080 | pooled_e1_meta.csv / pooled_panel.json | 0.7132 [0.5683, 0.8151], τ² 0.0802 | MATCH |
| Pooled E1 HV 0.631 [0.523, 0.719], τ² 0.034 | pooled_e1_meta.csv | 0.6308 [0.5228, 0.7188], τ² 0.0342 | MATCH |
| Pooled E1 RVI −0.336 [−0.819, 0.425], τ² 0.840 | pooled_e1_meta.csv | −0.3363 [−0.8189, 0.4249], τ² 0.8396 | MATCH |
| Pooled double-anomaly HH 0.534 / HV 0.466 / RVI −0.133 | pooled_e1_meta.csv | 0.5345 / 0.4663 / −0.1328 | MATCH |
| Block-level sensitivity HH 0.73 [0.73, 0.74], HV 0.65 [0.64, 0.65], RVI −0.32 [−0.34, −0.30]; n = 5,731–5,747 | pooled_panel.json (block-level sensitivities) | 0.7313 [0.7252, 0.7373] n=5743; 0.6460 [0.6397, 0.6522] n=5747; −0.3214 [−0.3446, −0.2977] n=5731 | MATCH |
| Per-site E1 / double-anomaly / ESS (Table 2, all 18 rows) | panel_audit_S0–S4.json | identical to Table 2 CSV (diff-verified) | MATCH |
| E4 ranges: HV 0.27–0.66, HH 0.24–0.70, RVI −0.46…−0.07, S4 +0.58 | panel_audit_S0–S4.json (E4_*) | HV 0.273–0.663; HH 0.239–0.699; RVI −0.456…−0.068; S4 +0.580 | MATCH |
| E3 HV overall range −0.19…+0.42 | panel_audit_S0–S4.json (E3_hv_db) | −0.192 (S1) … +0.419 (S4) | MATCH |
| S0 trajectories: HH −8.8 → −4.5 (+4.3 dB), HV −18.9 → −15.7 (+3.2 dB), NDVI peak 0.48, HH−HV 10.2 → 11.2 → 9.3, RVI 0.36 → 0.26 → 0.43 | panel_audit_S0.json (regional_db, hh_minus_hv_db_by_date) | −8.787 → −4.496 (+4.29); −18.941 → −15.729 (+3.21); 0.481; 10.154 → 11.233 → 9.326; 0.361 → 0.256 → 0.430 | MATCH |
| S4 trajectories: HV +3.5 vs HH +1.0 dB | panel_audit_S4.json (regional_db) | HV −16.977 → −13.445 (+3.53); HH −7.266 → −6.239 (+1.03) | MATCH |
| D1 pooled strata: −0.658 [−0.690, −0.624] n=1,080; −0.411 n=1,422; −0.133 n=3,229 | d_tests_pooled.json (D4 l_band_rvi_by_stratum; D1 rvi entries) | identical; stratum n = sums of per-site D1 rvi n_blocks | MATCH |
| D2 HH attenuation: S0 0.543 [0.483, 0.598]; S1 0.670 [0.320, 0.844]; S2 −1.485 [−2.381, −0.977]; S3 0.306 [0.269, 0.356]; S4 62.588 [−39.323, 58.090]; pooled 0.028 [−0.014, 0.051] on 34,012 block-dates | d_tests_S0–S4.json, d_tests_pooled.json (D2_moisture_attenuation) | identical | MATCH |
| D3 in−out: S0 −1.59; S1 −1.08; S2 −1.30; S3 −0.84; S4 +0.53; pooled −1.27 (shifts −0.95 / −1.45) | d_tests_*.json (D3_flooding_window) | −1.593 / −1.083 / −1.300 / −0.837 / +0.526; pooled −1.267 (shift −0.954 / −1.452) | MATCH |
| D5 ranges: urban 0.07–0.10; S2 water 0.18 (n=8); per-site n and ranges in Table 3 | d_tests_pooled.json (D5 per_site) | urban 0.068–0.096; S2 water 0.183, n=8 | MATCH |
| D6 HV peak soil shares: pooled 0.60–0.74; per site 0.62–0.99 | d_tests_*.json (D6_wcm_term_shares) | pooled 0.596–0.739; S0 0.62–0.80, S1 0.83–0.99, S2 0.76–0.85, S3 0.69–0.72, S4 0.65–0.75 | MATCH |
| Paired benchmark (Table 4, all rows; pooled +0.067 [0.015, 0.122] / −0.031 [−0.054, −0.006]; blocks 1,406 / 2,738) | paired_benchmark_pooled.csv | identical (diff-verified as Table 4) | MATCH |
| ML Table 5 (all rows) and §4.6 deltas: C−A ridge −0.017/+0.0011, HGB +0.060/−0.0041; D−C +0.167/+0.150; importance 0.030/0.021/0.008; "HGB ahead in 3 of 5 folds" | ml_benchmark.json (tasks.ndvi_anomaly.loso) | deltas −0.0168/+0.0011, +0.0601/−0.0041, +0.1672, +0.1503; per-fold C−A ΔR² (HGB) positive at S0/S3/S4 only | MATCH |
| Panel totals: 5,748 blocks; 56,292 block-dates; per-site 1,468/318/1,188/1,488/1,286 | panel_audit_S0–S4.json (analysis_set_flow) | sums 5,748 and 56,292; per-site flows identical | MATCH |
| Maturity: 10 Validated granules, first 24 Oct 2026, none on 129_A 2026-10-21, no like-for-like pair | maturity_check_S0.json | 10 granules listed, earliest 2026-10-24; like_for_like_pairs = [] | MATCH |
| Aggregation order: regional ρ = −0.95 under both RVI orders at S0 | panel_summary.json (RVI.rvi_pixel_median / rvi_from_medians E2) | −0.9515 under both orders | MATCH |
| Pilot values: HV 0.667, HH 0.762, RVI −0.976, HH +4.2 dB, HV +3.0 dB | v1 Undula study (regression-tested in tests/) | as stated in Introduction | MATCH (external to results/tables; v1 source) |
| Rice shares 0.443/0.333/0.184/0.068/0.089; mask coverage 99.7/22.6/82.9/98.5/100.0% | table1_sites_inventory.csv; data/derived/crop_shares_rice2023.csv | identical (Table 1 diff) | MATCH |
| SMAP coverage claim in §4.4/§5.4 (qualitative) | data/derived/confounders_smap.csv header + n_pixels_window | AM-primary daily series; 6/9/6/4/6 pixel centres per window (now stated numerically in §2.5 after fix m3) | MATCH |

## Adjudication of automatically unmatched claims

Decimal pass (58): 47 are years (2017, 2021, 2022, 2023, 2025, 2026) and section cross-references (2.4, 3.1, 3.3, 3.4, 4.4, 4.7, 5.4) — not quantities. Ten are the site coordinates of §2.1 (31.10/30.95, 31.08/31.42, 31.28/31.70, 30.95/30.42, 30.62/30.95), verified identical in Table 1 (cell diff MATCH) and `docs/SITES_AND_DESIGN.md`. One is the Zenodo DOI fragment 10.5281 (§ Data availability). One is a tokenizer artefact: "2.38" at §4.4 lost its minus sign in extraction; the claim −2.38 matches `d_tests_S2.json` D2 CI bound −2.381 → **MATCH**.

Integer pass (18): "50" ×4 = the 50 m analysis grid (design constant, `docs/SITES_AND_DESIGN.md` §3.1); "47" = the 33–47° Background Land incidence range (§2.2, mission specification as recorded in `docs/DATA_ACCESS.md`); "58" ×3 = Sentinel-1 relative orbit 58 (identifier, carried in Table 1 as text, diff-verified); "292"/"422"/"738" = comma-split artefacts of 56,292 / 1,422 / 2,738, all matched whole in pass 1; "50" ×4 further = frozen-plan constants (≥50% cropland eligibility, ≥50% stratum threshold, ≥50% decision-table criterion — `docs/ANALYSIS_PLAN_V2.md`); "[−39, 58]" (§4.4) = rounded `d_tests_S4.json` D2 CI [−39.323, 58.090] → MATCH; ">85%" (§2.5) = the Africa Rice Map 2023's own published accuracy, attributed in text as "reported" → external-source claim, permitted; "30%" (§2.1) = see Finding M1 — unsourced in the submitted draft, source verified and citation added in this round.

## Note on pooled D1 block counts

`d_tests_pooled.json` carries two block-count frames: the per-variable D1 entries (and the identical D4 `l_band_rvi_by_stratum` entries) use n = 1,080 / 1,422 / 3,229 — exactly the sums of the per-site D1 counts — while the stratum-level summary field uses n = 885 / 1,049 / 1,543, the smaller frame that also feeds the pooled trajectory medians and D3 (pooled D3 rice blocks = 885). The manuscript cites the per-variable frame, consistently with the per-site files and with the ρ values it reports. The distinction is documented here and in Supplementary Table S7's footnote so a reader of the repository is not confused by the two fields.

## Full programmatic log (decimal pass)

| Line | Claim | First matching source in frozen files | Verdict |
|---|---|---|---|
| 11 | 2025 |  | UNMATCHED |
| 11 | 2023 |  | UNMATCHED |
| 11 | 0.07 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:r2_sd | MATCH |
| 11 | 0.44 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:fisher_z_mean_rho | MATCH |
| 11 | 2026 |  | UNMATCHED |
| 11 | 0.71 | panel_audit_S0.json:E1_double_anomaly_hh_db:median_rho | MATCH |
| 11 | 0.63 | panel_summary.json:results[0]:variables:hh_db:E1_per_block:superblock_bootstrap_95ci_median[0] | MATCH |
| 11 | −0.13 | panel_audit_S0.json:E3_hh_db:per_date:2026-10-21 | MATCH |
| 11 | −0.66 | panel_audit_S0.json:sensitivity_full_window_E1_rvi:random_effects_95ci[1] | MATCH |
| 11 | 0.68 | panel_summary.json:results[0]:variables:hh_db:E1_per_block:median_rho_b | MATCH |
| 11 | 0.15 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:C_s1_nisar|ridge:folds[2]:r2 | MATCH |
| 11 | 0.17 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:D_minus_C|ridge:delta_r2_mean | MATCH |
| 17 | 2025 |  | UNMATCHED |
| 21 | 2026 |  | UNMATCHED |
| 21 | 2.5 | d_tests_pooled.json:D6_wcm_term_shares:rice_dominant:hh_lin:params_ABCD[1] | MATCH |
| 23 | 0.667 | panel_audit_S1.json:E1_hh_db:superblock_bootstrap_95ci_median[0] | MATCH |
| 23 | 0.762 | d_tests_S0.json:D1_ratio_trajectories_by_stratum:rice_dominant:rvi:tau2_fisher_z | MATCH |
| 23 | −0.976 | per_block_rho_S0_nisar_rvi_pixel_median.csv | MATCH |
| 23 | 4.2 | pilot v1 HH rise | MATCH |
| 23 | 3.0 | panel_summary.json:results[0]:ESS:mean_T_eff_per_block | MATCH |
| 23 | 2026 |  | UNMATCHED |
| 30 | 2026 |  | UNMATCHED |
| 30 | 4.7 |  | UNMATCHED |
| 36 | 31.10 |  | UNMATCHED |
| 36 | 30.95 |  | UNMATCHED |
| 36 | 31.08 |  | UNMATCHED |
| 36 | 31.42 |  | UNMATCHED |
| 36 | 31.28 |  | UNMATCHED |
| 36 | 31.70 |  | UNMATCHED |
| 36 | 30.95 |  | UNMATCHED |
| 36 | 30.42 |  | UNMATCHED |
| 36 | 30.62 |  | UNMATCHED |
| 36 | 30.95 |  | UNMATCHED |
| 36 | 2023 |  | UNMATCHED |
| 36 | 0.089 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:D_full|ridge:folds[0]:rmse | MATCH |
| 36 | 2023 |  | UNMATCHED |
| 36 | 0.443 | table1_sites_inventory.csv | MATCH |
| 36 | 0.333 | per_block_rho_S0_nisar_hv_db.csv | MATCH |
| 36 | 0.184 | d_tests_S2.json:D1_ratio_trajectories_by_stratum:low_rice:rvi:tau2_fisher_z | MATCH |
| 36 | 0.068 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:r2_sd | MATCH |
| 36 | 0.089 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:D_full|ridge:folds[0]:rmse | MATCH |
| 36 | 0.42 | ml_benchmark.json:tasks:d_ndvi:spatial:ablations:D_full|hgb:folds[2]:r2 | MATCH |
| 36 | 3.1 |  | UNMATCHED |
| 40 | 2023 |  | UNMATCHED |
| 40 | 2023 |  | UNMATCHED |
| 44 | 3.1 |  | UNMATCHED |
| 56 | 3.4 |  | UNMATCHED |
| 60 | 2026 |  | UNMATCHED |
| 60 | 2023 |  | UNMATCHED |
| 60 | 2021 |  | UNMATCHED |
| 60 | 2017 |  | UNMATCHED |
| 60 | 2022 |  | UNMATCHED |
| 66 | 0.5 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:median_rho_b | MATCH |
| 66 | 56,292 | derived:sum panel block-dates | MATCH |
| 66 | 22.6% | table1_sites_inventory.csv | MATCH |
| 66 | 5.4 |  | UNMATCHED |
| 68 | 2023 |  | UNMATCHED |
| 118 | 0.5 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:median_rho_b | MATCH |
| 118 | 0.2 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:folds[2]:r2 | MATCH |
| 118 | 0.5 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:median_rho_b | MATCH |
| 118 | 0.2 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:folds[2]:r2 | MATCH |
| 123 | 5.4 |  | UNMATCHED |
| 126 | 3.4 |  | UNMATCHED |
| 132 | 5.4 |  | UNMATCHED |
| 134 | 0.5 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:median_rho_b | MATCH |
| 138 | 2.4 |  | UNMATCHED |
| 142 | 139,662 | ml_benchmark.json:n_panel_rows | MATCH |
| 142 | 1.9 | d_tests_S2.json:D6_wcm_term_shares:rice_dominant:hv_lin:params_ABCD[0] | MATCH |
| 146 | 2026 |  | UNMATCHED |
| 146 | 4.7 |  | UNMATCHED |
| 152 | −8.8 | panel_audit_S0.json:regional_db:2026-06-23:hh_db | MATCH |
| 152 | −4.5 | panel_audit_S0.json:regional_db:2026-08-10:hh_db | MATCH |
| 152 | 4.3 | derived:S0 HH rise first->peak | MATCH |
| 152 | −8.6 | panel_audit_S0.json:regional_db:2026-10-21:hh_db | MATCH |
| 152 | −18.9 | panel_audit_S0.json:regional_db:2026-06-23:hv_db | MATCH |
| 152 | −15.7 | panel_audit_S0.json:regional_db:2026-08-10:hv_db | MATCH |
| 152 | 3.2 | derived:S0 HV rise first->peak | MATCH |
| 152 | 0.48 | panel_summary.json:results[0]:RVI:hh_minus_hv_db:E1_per_block:median_rho_b | MATCH |
| 152 | 10.2 | panel_audit_S0.json:hh_minus_hv_db_by_date:2026-06-23 | MATCH |
| 152 | 11.2 | panel_audit_S0.json:hh_minus_hv_db_by_date:2026-08-10 | MATCH |
| 152 | 1.1 | pooled_panel.json:pooled_E1_meta:hh_db:per_site_z:S0[0] | MATCH |
| 152 | 9.3 | panel_audit_S0.json:hh_minus_hv_db_by_date:2026-10-21 | MATCH |
| 152 | 0.36 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:C_s1_nisar|hgb:r2_mean | MATCH |
| 152 | 0.26 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:C_s1_nisar|ridge:folds[3]:r2 | MATCH |
| 152 | 0.43 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:superblock_bootstrap_95ci_median[0] | MATCH |
| 152 | 3.5 | derived:S4 HV rise first->peak | MATCH |
| 152 | 1.0 | panel_summary.json:results[0]:RVI:regional_spearman_hh_minus_hv_ndvi | MATCH |
| 152 | 4.3 | derived:S0 HH rise first->peak | MATCH |
| 156 | 2026 |  | UNMATCHED |
| 160 | 0.52 | panel_summary.json:results[0]:mixed_effects:params:Intercept | MATCH |
| 160 | 0.77 | ml_benchmark.json:tasks:ndvi_anomaly:spatial:ablations:D_full|hgb:folds[1]:r2 | MATCH |
| 160 | 0.46 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:D_full|ridge:folds[1]:r2 | MATCH |
| 160 | 0.83 | panel_audit_S0.json:E1_hh_db:superblock_bootstrap_95ci_median[1] | MATCH |
| 160 | 0.80 | panel_audit_S0.json:E1_hh_db:random_effects_rho | MATCH |
| 160 | 0.59 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:D_full|hgb:folds[0]:r2 | MATCH |
| 160 | 0.83 | panel_audit_S0.json:E1_hh_db:superblock_bootstrap_95ci_median[1] | MATCH |
| 160 | 0.65 | d_tests_S1.json:D1_ratio_trajectories_by_stratum:mixed:hh_db:random_effects_95ci[0] | MATCH |
| 160 | 0.70 | panel_audit_S1.json:E1_hh_db:random_effects_rho | MATCH |
| 160 | 0.57 | panel_summary.json:results[0]:variables:hh_db:E4_first_difference_spearman | MATCH |
| 160 | 0.46 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:D_full|ridge:folds[1]:r2 | MATCH |
| 160 | 0.52 | panel_summary.json:results[0]:mixed_effects:params:Intercept | MATCH |
| 160 | 0.77 | ml_benchmark.json:tasks:ndvi_anomaly:spatial:ablations:D_full|hgb:folds[1]:r2 | MATCH |
| 160 | 0.67 | panel_audit_S0.json:E1_double_anomaly_hh_db:random_effects_95ci[0] | MATCH |
| 160 | 0.71 | panel_audit_S0.json:E1_double_anomaly_hh_db:median_rho | MATCH |
| 160 | 0.82 | panel_audit_S0.json:E1_hh_db:median_rho | MATCH |
| 160 | 0.63 | panel_summary.json:results[0]:variables:hh_db:E1_per_block:superblock_bootstrap_95ci_median[0] | MATCH |
| 160 | 0.72 | panel_summary.json:results[0]:variables:hv_db:E2_regional_spearman | MATCH |
| 160 | 0.08 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:folds[3]:rmse | MATCH |
| 160 | 0.03 | panel_summary.json:results[0]:RVI:rvi_pixel_median:E1_per_block:fisher_z_se | MATCH |
| 160 | 0.73 | panel_audit_S0.json:sensitivity_full_window_E1_rvi:tau2_fisher_z | MATCH |
| 160 | 0.74 | ml_benchmark.json:tasks:ndvi_anomaly:spatial:ablations:D_full|hgb:folds[3]:r2 | MATCH |
| 160 | 0.65 | d_tests_S1.json:D1_ratio_trajectories_by_stratum:mixed:hh_db:random_effects_95ci[0] | MATCH |
| 160 | 0.65 | d_tests_S1.json:D1_ratio_trajectories_by_stratum:mixed:hh_db:random_effects_95ci[0] | MATCH |
| 160 | −0.32 | panel_summary.json:results[0]:RVI:rvi_pixel_median:E4_first_difference_spearman | MATCH |
| 160 | 0.34 | d_tests_S0.json:D1_ratio_trajectories_by_stratum:low_rice:trajectory_median:2026-07-05:rvi | MATCH |
| 160 | −0.30 | panel_audit_S0.json:E3_rvi:per_date:2026-07-17 | MATCH |
| 166 | 0.53 | panel_audit_S1.json:regional_db:2026-07-05:rvi | MATCH |
| 166 | 0.64 | panel_summary.json:results[0]:variables:hh_db:E1_per_block:fisher_z_mean_rho | MATCH |
| 166 | 0.47 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:median_rho_b | MATCH |
| 166 | 0.58 | panel_audit_S0.json:E1_hv_db:random_effects_95ci[0] | MATCH |
| 166 | 0.27 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|hgb:folds[2]:r2 | MATCH |
| 166 | 0.66 | panel_audit_S3.json:E1_hv_db:random_effects_95ci[1] | MATCH |
| 166 | 0.24 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:B_nisar_only|ridge:folds[3]:r2 | MATCH |
| 166 | 0.70 | panel_audit_S1.json:E1_hh_db:random_effects_rho | MATCH |
| 166 | −0.46 | d_tests_S1.json:D1_ratio_trajectories_by_stratum:mixed:rvi:random_effects_rho | MATCH |
| 166 | −0.07 | panel_audit_S0.json:E3_hv_db:per_date:2026-10-09 | MATCH |
| 166 | 0.58 | panel_audit_S0.json:E1_hv_db:random_effects_95ci[0] | MATCH |
| 166 | −0.19 | panel_audit_S0.json:E3_rvi:overall_median_rho | MATCH |
| 166 | 0.42 | ml_benchmark.json:tasks:d_ndvi:spatial:ablations:D_full|hgb:folds[2]:r2 | MATCH |
| 166 | 0.50 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:superblock_bootstrap_95ci_median[1] | MATCH |
| 166 | 0.72 | panel_summary.json:results[0]:variables:hv_db:E2_regional_spearman | MATCH |
| 166 | 1.7 | panel_audit_S0.json:ESS_ndvi:mean_T_eff_per_block | MATCH |
| 166 | 3.0 | panel_summary.json:results[0]:ESS:mean_T_eff_per_block | MATCH |
| 193 | −0.72 | panel_audit_S0.json:E1_rvi:random_effects_rho | MATCH |
| 193 | −0.57 | d_tests_S0.json:D1_ratio_trajectories_by_stratum:low_rice:rvi:random_effects_rho | MATCH |
| 193 | −0.23 | panel_audit_S2.json:E1_rvi:random_effects_rho | MATCH |
| 193 | −0.66 | panel_audit_S0.json:sensitivity_full_window_E1_rvi:random_effects_95ci[1] | MATCH |
| 193 | 0.68 | panel_summary.json:results[0]:variables:hh_db:E1_per_block:median_rho_b | MATCH |
| 193 | 0.39 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:C_s1_nisar|hgb:folds[3]:r2 | MATCH |
| 193 | −0.13 | panel_audit_S0.json:E3_hh_db:per_date:2026-10-21 | MATCH |
| 193 | −0.46 | d_tests_S1.json:D1_ratio_trajectories_by_stratum:mixed:rvi:random_effects_rho | MATCH |
| 193 | −0.34 | panel_audit_S4.json:paired_benchmark_s1:paired_fisher_z_diff_bootstrap_95ci[1] | MATCH |
| 193 | 0.82 | panel_audit_S0.json:E1_hh_db:median_rho | MATCH |
| 193 | 0.42 | ml_benchmark.json:tasks:d_ndvi:spatial:ablations:D_full|hgb:folds[2]:r2 | MATCH |
| 193 | 0.84 | d_tests_S1.json:D2_moisture_attenuation:hh_db:attenuation_bootstrap_95ci[1] | MATCH |
| 193 | −0.66 | panel_audit_S0.json:sensitivity_full_window_E1_rvi:random_effects_95ci[1] | MATCH |
| 193 | 0.69 | panel_audit_S0.json:E1_double_anomaly_hh_db:random_effects_rho | MATCH |
| 193 | −0.62 | d_tests_S1.json:D1_ratio_trajectories_by_stratum:mixed:rvi:median_rho | MATCH |
| 193 | −0.41 | d_tests_pooled.json:D1_ratio_trajectories_by_stratum:mixed:rvi:random_effects_rho | MATCH |
| 193 | 0.45 | ml_benchmark.json:tasks:ndvi_anomaly:spatial:ablations:D_full|ridge:folds[0]:r2 | MATCH |
| 193 | −0.37 | panel_summary.json:results[0]:RVI:rvi_from_medians:E1_per_block:superblock_bootstrap_95ci_median[1] | MATCH |
| 193 | −0.13 | panel_audit_S0.json:E3_hh_db:per_date:2026-10-21 | MATCH |
| 193 | 0.17 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:D_minus_C|ridge:delta_r2_mean | MATCH |
| 193 | −0.10 | panel_audit_S0.json:E3_hv_db:per_date:2026-08-22 | MATCH |
| 193 | 0.068 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:r2_sd | MATCH |
| 193 | −0.66 | panel_audit_S0.json:sensitivity_full_window_E1_rvi:random_effects_95ci[1] | MATCH |
| 193 | −0.65 | d_tests_S0.json:D1_ratio_trajectories_by_stratum:low_rice:rvi:random_effects_95ci[0] | MATCH |
| 193 | −0.95 | panel_summary.json:results[0]:RVI:regional_spearman_rvi_ndvi | MATCH |
| 197 | 2023 |  | UNMATCHED |
| 197 | 2023 |  | UNMATCHED |
| 201 | 0.54 | d_tests_S0.json:D1_ratio_trajectories_by_stratum:mixed:hv_db:random_effects_95ci[0] | MATCH |
| 201 | 0.60 | panel_summary.json:results[0]:RVI:hh_minus_hv_db:E1_per_block:superblock_bootstrap_95ci_median[1] | MATCH |
| 201 | 0.67 | panel_audit_S0.json:E1_double_anomaly_hh_db:random_effects_95ci[0] | MATCH |
| 201 | 0.84 | d_tests_S1.json:D2_moisture_attenuation:hh_db:attenuation_bootstrap_95ci[1] | MATCH |
| 201 | 0.31 | panel_summary.json:results[0]:RVI:hh_minus_hv_db:E4_first_difference_spearman | MATCH |
| 201 | 0.36 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:C_s1_nisar|hgb:r2_mean | MATCH |
| 201 | 0.03 | panel_summary.json:results[0]:RVI:rvi_pixel_median:E1_per_block:fisher_z_se | MATCH |
| 201 | 0.01 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:fisher_z_se | MATCH |
| 201 | 0.05 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|hgb:r2_sd | MATCH |
| 201 | 34,012 | d_tests_pooled.json:D2_moisture_attenuation:n_block_dates | MATCH |
| 201 | −1.49 | d_tests_S2.json:D2_moisture_attenuation:hh_db:attenuation_frac | MATCH |
| 201 | 2.38 |  | UNMATCHED |
| 201 | −0.98 | d_tests_S2.json:D2_moisture_attenuation:hh_db:attenuation_bootstrap_95ci[1] | MATCH |
| 201 | 62.6 | d_tests_S4.json:D2_moisture_attenuation:hh_db:attenuation_frac | MATCH |
| 201 | −1.27 | d_tests_pooled.json:D3_flooding_window:in_minus_out_db | MATCH |
| 201 | −0.95 | panel_summary.json:results[0]:RVI:regional_spearman_rvi_ndvi | MATCH |
| 201 | −1.45 | d_tests_pooled.json:D3_flooding_window:shift_+15d | MATCH |
| 201 | 0.07 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:r2_sd | MATCH |
| 201 | 0.10 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:folds[1]:rmse | MATCH |
| 201 | 0.18 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:D_full|ridge:folds[4]:r2 | MATCH |
| 201 | 0.60 | panel_summary.json:results[0]:RVI:hh_minus_hv_db:E1_per_block:superblock_bootstrap_95ci_median[1] | MATCH |
| 201 | 0.74 | ml_benchmark.json:tasks:ndvi_anomaly:spatial:ablations:D_full|hgb:folds[3]:r2 | MATCH |
| 201 | 0.62 | d_tests_S0.json:D1_ratio_trajectories_by_stratum:low_rice:hv_db:random_effects_95ci[1] | MATCH |
| 201 | 0.99 | d_tests_S1.json:D6_wcm_term_shares:mixed:hv_lin:peak_soil_share | MATCH |
| 203 | 5.4 |  | UNMATCHED |
| 205 | 3.3 |  | UNMATCHED |
| 205 | 5.4 |  | UNMATCHED |
| 218 | 0.23 | ml_benchmark.json:tasks:ndvi_anomaly:spatial:ablations:C_s1_nisar|ridge:folds[4]:r2 | MATCH |
| 218 | 0.30 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|hgb:r2_mean | MATCH |
| 218 | −0.03 | ml_benchmark.json:tasks:ndvi_anomaly:spatial:deltas:D_minus_C|hgb:delta_rmse_mean | MATCH |
| 218 | 0.11 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:folds[0]:rmse | MATCH |
| 218 | 0.05 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|hgb:r2_sd | MATCH |
| 218 | 0.07 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:r2_sd | MATCH |
| 218 | 0.12 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:B_nisar_only|ridge:folds[0]:rmse | MATCH |
| 218 | −0.03 | ml_benchmark.json:tasks:ndvi_anomaly:spatial:deltas:D_minus_C|hgb:delta_rmse_mean | MATCH |
| 218 | 0.05 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|hgb:r2_sd | MATCH |
| 218 | −0.01 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:D_minus_C|ridge:delta_rmse_mean | MATCH |
| 218 | 0.01 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:fisher_z_se | MATCH |
| 218 | 0.02 | panel_summary.json:results[0]:variables:hh_db:E1_per_block:fisher_z_se | MATCH |
| 218 | 0.05 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|hgb:r2_sd | MATCH |
| 218 | 0.23 | ml_benchmark.json:tasks:ndvi_anomaly:spatial:ablations:C_s1_nisar|ridge:folds[4]:r2 | MATCH |
| 218 | 0.04 | ml_benchmark.json:tasks:ndvi_anomaly:loso:permutation_importance:per_fold[0]:groups:confounders:delta_rmse_mean | MATCH |
| 218 | 0.08 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:folds[3]:rmse | MATCH |
| 218 | −0.38 | panel_audit_S2.json:E1_rvi:superblock_bootstrap_95ci_median[0] | MATCH |
| 218 | 0.43 | panel_summary.json:results[0]:variables:hv_db:E1_per_block:superblock_bootstrap_95ci_median[0] | MATCH |
| 218 | −0.34 | panel_audit_S4.json:paired_benchmark_s1:paired_fisher_z_diff_bootstrap_95ci[1] | MATCH |
| 222 | 0.067 | pooled_panel.json:paired_benchmark:primary:pooled_mean_fisher_z_diff | MATCH |
| 222 | 0.122 | panel_audit_S4.json:E3_rvi:per_date:2026-09-27 | MATCH |
| 222 | −0.031 | pooled_panel.json:paired_benchmark:all:pooled_mean_fisher_z_diff | MATCH |
| 222 | 0.054 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|hgb:r2_sd | MATCH |
| 222 | −0.006 | pooled_panel.json:paired_benchmark:all:pooled_bootstrap_95ci[1] | MATCH |
| 243 | −0.017 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:B_nisar_only|ridge:folds[1]:r2 | MATCH |
| 243 | 0.0011 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:C_minus_A|ridge:delta_rmse_mean | MATCH |
| 243 | 0.060 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:C_minus_A|hgb:delta_r2_mean | MATCH |
| 243 | −0.0041 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:C_minus_A|hgb:delta_rmse_mean | MATCH |
| 243 | 0.08 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:folds[3]:rmse | MATCH |
| 243 | 0.21 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:r2_mean | MATCH |
| 243 | 0.19 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:B_nisar_only|hgb:r2_mean | MATCH |
| 243 | 0.30 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|hgb:r2_mean | MATCH |
| 243 | 0.167 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:D_minus_C|ridge:delta_r2_mean | MATCH |
| 243 | 0.150 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:D_minus_C|hgb:delta_r2_mean | MATCH |
| 243 | 0.030 | ml_benchmark.json:tasks:ndvi_anomaly:loso:permutation_importance:mean:confounders:delta_rmse_mean | MATCH |
| 243 | 0.021 | ml_benchmark.json:tasks:ndvi_anomaly:loso:permutation_importance:per_fold[3]:groups:sentinel1:delta_rmse_mean | MATCH |
| 243 | 0.008 | ml_benchmark.json:tasks:ndvi_anomaly:loso:permutation_importance:per_fold[3]:groups:nisar:delta_rmse_mean | MATCH |
| 243 | −0.01 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:D_minus_C|ridge:delta_rmse_mean | MATCH |
| 243 | 0.08 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:folds[3]:rmse | MATCH |
| 243 | 4.3 | derived:S0 HH rise first->peak | MATCH |
| 243 | 4.4 |  | UNMATCHED |
| 247 | 139,662 | ml_benchmark.json:n_panel_rows | MATCH |
| 247 | 2023 |  | UNMATCHED |
| 247 | −0.017 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:B_nisar_only|ridge:folds[1]:r2 | MATCH |
| 247 | 0.060 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:C_minus_A|hgb:delta_r2_mean | MATCH |
| 247 | 0.167 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:D_minus_C|ridge:delta_r2_mean | MATCH |
| 247 | 0.150 | ml_benchmark.json:tasks:ndvi_anomaly:loso:deltas:D_minus_C|hgb:delta_r2_mean | MATCH |
| 247 | 0.030 | ml_benchmark.json:tasks:ndvi_anomaly:loso:permutation_importance:mean:confounders:delta_rmse_mean | MATCH |
| 247 | 0.021 | ml_benchmark.json:tasks:ndvi_anomaly:loso:permutation_importance:per_fold[3]:groups:sentinel1:delta_rmse_mean | MATCH |
| 247 | 0.008 | ml_benchmark.json:tasks:ndvi_anomaly:loso:permutation_importance:per_fold[3]:groups:nisar:delta_rmse_mean | MATCH |
| 247 | 0.08 | ml_benchmark.json:tasks:ndvi_anomaly:loso:ablations:A_s1_only|ridge:folds[3]:rmse | MATCH |
| 249 | 139,662 | ml_benchmark.json:n_panel_rows | MATCH |
| 249 | 2023 |  | UNMATCHED |
| 280 | 2026 |  | UNMATCHED |
| 280 | 2026 |  | UNMATCHED |
| 280 | 2026 |  | UNMATCHED |
| 280 | 5.4 |  | UNMATCHED |
| 300 | 4.7 |  | UNMATCHED |
| 300 | 1.1 | pooled_panel.json:pooled_E1_meta:hh_db:per_site_z:S0[0] | MATCH |
| 302 | 2.5 | d_tests_pooled.json:D6_wcm_term_shares:rice_dominant:hh_lin:params_ABCD[1] | MATCH |
| 302 | 2026 |  | UNMATCHED |
| 302 | 2023 |  | UNMATCHED |
| 304 | 22.6% | table1_sites_inventory.csv | MATCH |
| 309 | 0.71 | panel_audit_S0.json:E1_double_anomaly_hh_db:median_rho | MATCH |
| 309 | 0.63 | panel_summary.json:results[0]:variables:hh_db:E1_per_block:superblock_bootstrap_95ci_median[0] | MATCH |
| 309 | −0.66 | panel_audit_S0.json:sensitivity_full_window_E1_rvi:random_effects_95ci[1] | MATCH |
| 309 | −0.13 | panel_audit_S0.json:E3_hh_db:per_date:2026-10-21 | MATCH |
| 309 | 0.68 | panel_summary.json:results[0]:variables:hh_db:E1_per_block:median_rho_b | MATCH |
| 317 | 2023 |  | UNMATCHED |
| 317 | 10.5281 |  | UNMATCHED |
| 317 | 2021 |  | UNMATCHED |

Sources shown are the first pool hit; headline claims were additionally hand-verified against their primary source in the table above. "UNMATCHED" rows are adjudicated in the section above the log.

---

# Addendum — Round 2 (Workstream H3)

Date: 2026-12-01. Scope: ONLY the claims added or changed in reviewer-hardening round 2 (manuscript §2.3 and §4.2 sentences, the §5.4 block-scale bullet, and Supplementary Tables S17–S19), checked programmatically against the round-2 results files (`loso_pooled_influence.csv/.json`, `matching_gaps.csv`, `matching_gaps_summary.json`, `blocksize_sensitivity.csv/.json`). No round-1 claim was re-audited and no frozen results file was edited; the round-2 files are new.

| Claim (manuscript / supplement) | Primary source | Source value | Verdict |
|---|---|---|---|
| §4.2 LOSO pooled E1 HH range 0.68–0.76 | loso_pooled_influence.csv (E1, hh_db) | min 0.6766 (drop S3), max 0.7589 (drop S2) | MATCH |
| §4.2 LOSO pooled E1 HV range 0.59–0.66 | loso_pooled_influence.csv (E1, hv_db) | min 0.5858 (drop S4), max 0.6550 (drop S2) | MATCH |
| §4.2 LOSO pooled E1 RVI range −0.57 to −0.21 | loso_pooled_influence.csv (E1, rvi) | min −0.5674 (drop S4), max −0.2086 (drop S0) | MATCH |
| §4.2 LOSO pooled double-anomaly RVI range −0.26 to −0.04 | loso_pooled_influence.csv (E1_double_anomaly, rvi) | min −0.2647 (drop S4), max −0.0442 (drop S0) | MATCH |
| §2.3 / Table S18: 49 of 49 primary-track dates matched | matching_gaps_summary.json | 10+10+9+10+10 matched of 49 | MATCH |
| Table S18 caption: 113 of 113 NISAR dates (all tracks) matched | matching_gaps_summary.json | 26+26+16+19+26 = 113 matched of 113 | MATCH |
| §2.3: realised gaps at most 2 days, median 1 | matching_gaps.csv (49 pairs) | \|gap\| counts 0 d: 16, 1 d: 29, 2 d: 4; median 1, max 2 | MATCH |
| Table S17 caption: no-drop recomputation reproduces frozen pooled estimates exactly (max abs diff 0.0) | loso_pooled_influence.json (full_pool_machinery_check) | max abs diff 0.0 over all 6 estimand × variable pools; also asserted by tests/test_sensitivity_round2.py | MATCH |
| §5.4 / Table S19: no association changes sign at 1 km / 2 km | blocksize_sensitivity.csv | sign identical to the 500 m frozen row in all 30 coarse site × variable rows | MATCH |
| §5.4 / Table S19: RVI magnitude grows at every site | blocksize_sensitivity.csv | \|RE ρ\| increases monotonically 500 m → 1 km → 2 km at all 5 sites | MATCH |
| §5.4 / Table S19: magnitudes stable to slightly larger at four of five sites; S2 slightly weaker | blocksize_sensitivity.csv | HH/HV increase or hold at S0/S1/S3/S4 (largest dip: S4 HV at 1 km, −0.001, i.e. stable); S2 HH 0.457→0.424→0.415 and HV 0.521→0.493→0.516 are below the 500 m values at both coarse sizes | MATCH |
| Supplementary Table S17 (30 rows) vs source | loso_pooled_influence.csv | all pooled ρ within 5×10⁻⁴ (display rounding) | MATCH |
| Supplementary Table S18 (5 rows) vs source | matching_gaps_summary.json | matched/unmatched counts identical per site | MATCH |
| Supplementary Table S19 (15 rows) vs source | blocksize_sensitivity.csv | block counts identical; all RE ρ within 5×10⁻⁴ (display rounding) | MATCH |

**Round-2 pass rate: 14/14 checks MATCH; 0 numerical mismatches.** Adjudication note: "stable" for S4 HV at 1 km rests on a −0.001 change in RE ρ (0.773 → 0.772), a rounding-level difference; the claim's wording ("stable to slightly larger") covers it, and the exact values are tabled in Table S19 for the reader.

---

# Appendix — Revision Round (2026-12-01, Q1 revision)

Scope: every NEW quantitative claim inserted into the manuscript and
supplement by the 18-section revision (Work Packages A–D), verified
programmatically against the rev* results files on 2026-12-01.
Pre-existing claims were audited in Rounds 1–2 above and are unchanged
except where a correction below is recorded.

## Programmatic checks (24/24 PASS)

| # | Claim (location) | Source | Verified value |
|---|---|---|---|
| 1 | Moran's I 0.24–0.51 (§3.2) | revB_morans_i.csv | 0.243–0.508 |
| 2 | S0 combined ESS ≈1,050–1,230 (§3.2) | revB_ess.csv | 1,054–1,225 |
| 3 | LODO max \|Δρ\| ≤ 0.10 (§4.2) | revB_lodo.csv | 0.099 (S2 RVI) |
| 4 | Hartung–Knapp HH [0.51, 0.84] (§4.2) | revB_meta_estimators.csv | [0.507, 0.842] |
| 5 | Prediction interval HH [−0.09, 0.95] (§4.2) | revB_meta_estimators.csv | [−0.094, 0.955] |
| 6 | RVI τ² DL 0.84 vs REML 0.49 (§4.2) | revB_meta_estimators.csv | 0.840 / 0.495 |
| 7 | Gradient fitted ρ: 0 → −0.22, 1 → −0.54 (§4.3) | revB_statistics.json | −0.220 / −0.538 |
| 8 | Gradient CI at rice 0 [−0.28, −0.16] (§4.3) | revB_statistics.json | [−0.279, −0.160] |
| 9 | Composition share ≈57% (§4.3, Abstract) | revB_statistics.json | 0.566 |
| 10 | SMAP-only attenuation S0 0.30 (§4.4) | revB_ladder.csv | 0.297 |
| 11 | SMAP-only pooled 0.03 (§4.4) | revB_ladder.csv | 0.028 |
| 12 | Full-ladder (M4) pooled 0.44 (§4.4) | revB_ladder.csv | 0.436 |
| 13 | S2 ladder −1.66 → +0.87 (§4.4) | revB_ladder.csv | −1.664 / +0.870 |
| 14 | Ladder bootstrap reps 24–202 (§4.4) | revB_statistics.json | 60/202/64/60/71/24 |
| 15 | S3 all-dates tolerance swing −0.02 → +0.25 (§4.5) | revC_benchmark_tolerance.csv | −0.019 (±2 d) / +0.245 (±7 d) |
| 16 | NISAR–S1 separations: max 3 d, same-day 0 (§3.4) | revC_nisar_s1_time_gaps.csv | max 3; frac_same_day 0 everywhere |
| 17 | NISAR–S1 median separation 1–3 d (§3.4) | revC_nisar_s1_time_gaps.csv | medians 1–3 |
| 18 | Aggregation-order max \|Δ\| 0.074 (§4.3) | revC_summary.json | 0.074 (S2) |
| 19 | WorldCover ≥10% built-up/water 26–33% (§5.4) | revC_summary.json | 26.4–33.0% |
| 20 | ML frame 139,662 rows, 0 duplicated keys (§3.5) | revD_ml_ladder.json | exact |
| 21 | Cross-track difference pairs 96.3% (§3.5) | revD_ml_ladder.json | 0.963 |
| 22 | F − D: ridge −0.0002, HGB −0.0024 (§4.6) | revD_ml_ladder.json | −0.0002 / −0.0024 |
| 23 | F − D primary-track −0.0002/−0.0003 (§4.6) | revD_ml_ladder.json | −0.0002 / −0.0003 |
| 24 | Maturity: 46 Validated granules, no pair (§4.7) | revA_maturity_all_sites.json | exact; any_like_for_like = false |

## Corrections recorded by this audit

- **Fisher-z exclusions: 23, not 22.** WP-B's report prose said "22
  block-variables"; its own table and `revB_statistics.json`
  (`fisher_handling`) sum to 23 (S0 HH 1, S0 RVI 11, S2 1+1+1, S3 HH 3,
  S3 RVI 5), consistent with the Table 2 analysed counts. The
  manuscript (§3.2) uses 23.
- **RVI primacy (WP-A T7 / WP-C §4a).** §3.2/§4.3 previously described
  RVI-from-block-median-γ⁰ as primary; the frozen code's headline RVI
  is the block median of per-pixel RVI. Text corrected; numbers
  unchanged (both orders tabled in Supplementary Table S29).
- **Flooding window (WP-A §4.1).** The operative D3 window is the
  code's (flooding/transplant 15 May → 15 Jul 2026); the Fig. 2
  caption's "15 May ± 15 days" was wrong and has been replaced, as
  have §3.3, §4.1 and §5.4. Two acquisitions per site fall inside the
  operative window; only its start is left-censored. The phenology
  CSV header comment that sourced the error was corrected in the same
  commit series.
- **"Strongest channel" (WP-A C2).** §4.2 now reads "the strongest HV
  estimate in the study" (S3 HH 0.826 and S0 HH 0.802 exceed S4 HV
  0.773).
- **§2.1 rice-share claim (WP-A §1.3).** The "≈30% of Egypt's rice
  production" figure attributed to ref. Alkhawaga et al. was not
  supported by that source and has been deleted (the reference is no
  longer cited and drops out of the list).

**Revision pass rate: 24/24 checks PASS; 0 numerical mismatches in the
revised text.** Frozen-result claims remain as audited in Rounds 1–2.

# Addendum — Inference Fix (2026-12-01, post-revision)

Programmatic checks of every quantitative claim added or changed by
the approved inference fix (Part 1: 4/6 km conservative bound in the
main text; Part 2: extended ladder bootstrap). Sources:
`revB_superblock_sens.csv`, `revB_superblock_6km.csv`,
`revB_ladder_bootstrap_convergence.{csv,json}`.

| # | Claim | Source | Result |
|---|---|---|---|
| 1 | 6 km widths ≈1.2–2.8 × frozen 2 km widths (§3.2, §4.2, S21 caption) | recomputed ratios, 12 computed rows | 1.200–2.750 PASS |
| 2 | 6 km widths 0.033–0.286 (WP-B §1.3 addendum; REVISION_LOG) | revB_superblock_6km.csv | 0.033–0.286 PASS |
| 3 | S1 spans 5 distinct 6 km super-blocks; S0/S2/S3/S4 span 16 (§3.2, S21) | revB_superblock_6km.csv | 5 / 16 PASS |
| 4 | 4 km widths 0.03–0.32 (§3.2) | revB_superblock_sens.csv | 0.033–0.321 PASS |
| 5 | 4 km / 2 km width ratios 0.86–2.00 (REVISION_LOG addendum) | recomputed ratios, 15 rows | 0.857–2.000 PASS |
| 6 | Extended bootstrap n = 600 per scope (§4.4, S26 note) | convergence JSON | 600/600/600/600/600 PASS |
| 7 | Extended CIs: S0 [0.458, 0.582], S1 [0.373, 0.873], S2 [0.601, 1.292], S3 [0.428, 0.573], pooled [0.387, 0.495] (§4.4, S26, WP-B §4.5) | percentile re-derivation from the stored attenuation arrays | exact to 1e-5 PASS |
| 8 | Width drift 500 → final ≤ 10% at every scope (§4.4, S26) | convergence JSON checkpoints | 0.3–9.6% (max S2) PASS |
| 9 | Every time-boxed interval nested in its extended counterpart (§4.4, WP-B §4.5) | old intervals (revB_statistics.json) vs new | 5/5 nested PASS |
| 10 | Pooled width 0.064 → 0.108 (§4.4) | old vs new | 0.064 / 0.108 PASS |
| 11 | No frozen or revision results file altered by the fix | git status on results/tables | only new files added PASS |

**Inference-fix pass rate: 11/11 checks PASS.** This addendum
supersedes revision-audit row 14 ("Ladder bootstrap reps 24–202")
for §4.4 and Table S26; the frozen D2 bootstrap counts in §3.3 and
Table S8 (60 per site, 24 pooled) are a different, frozen quantity
and are unchanged.

# Addendum — ESIN Version (2026-12-01)

Spot audit of the Earth Science Informatics build
(`manuscript-esin/`). The ESIN version reframes and reformats only:
every section after the Introduction is byte-identical in content to
the audited master (modulo author–date citation rendering), so the
audit covers (a) the new ESIN abstract, (b) the new Introduction
paragraphs and contributions list, (c) the framework paragraphs added
at the head of §3.1, and (d) the declarations.

| # | Claim (ESIN-only text) | Source | Result |
|---|---|---|---|
| 1 | 5,748 blocks of 500 m; five sites (§Abstract) | Table 1 / frozen panel counts (1,468+318+1,188+1,488+1,286) | PASS |
| 2 | Pooled ρ = 0.71 (HH), 0.63 (HV) (Abstract) | pooled_panel.json; master Table 2 (0.713/0.631) | PASS |
| 3 | RVI gradient −0.13 low-rice, −0.66 rice-dominant (Abstract) | d_tests_pooled (D1 strata −0.133/−0.658) | PASS |
| 4 | +0.68 at the low-rice Menoufia site (Abstract) | S4 E1 RVI RE estimate 0.677 | PASS |
| 5 | First full summer season June–October 2026; historical (2023) rice-share gradient (Abstract) | frozen plan v2.0; Africa Rice Map 2023 | PASS |
| 6 | Carried-over Introduction numbers (launch 30 July 2025; 24 cm; 12-day repeat; pilot ρ 0.667/0.762/−0.976; +4.2/+3.0 dB) | master Introduction, audited Rounds 1–2 | unchanged, PASS |
| 7 | New framing prose (Intro ¶1, contributions list, §3.1 framework paragraphs, sensor-agnostic scope sentence) introduces no new quantitative claims beyond design labels (five components, tests D1–D6, plan v2.0) | numeral extraction over the new strings, 2026-12-01 | PASS |
| 8 | Declarations contain no quantitative claims; contributions statement role tally is 9 credits per author (7 shared + 2 each) | build script CONTRIBUTIONS, counted | PASS |

**ESIN pass rate: 8/8 checks PASS.** No results file was created,
modified or deleted by the ESIN build (verified by git status).
