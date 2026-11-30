# ML Module — Pre-specified Added-Value Benchmark (Step 06)

**Status:** protocol frozen 2026-11-30, *before* any ML result was computed.
**Code:** `src/06_ml_benchmark.py` · **Tests:** `tests/test_ml_benchmark.py` ·
**Output:** `results/tables/ml_benchmark.json`

## 1. Role in the paper

The machine-learning module is a **secondary, supportive analysis**. The
paper's primary evidence remains the step-05 panel analysis (per-block
Spearman, mixed-effects models, super-block bootstrap) and the RVI
mechanism investigation (D1–D6). The ML module answers one additional,
narrowly framed question that the panel statistics do not answer directly:

> Does NISAR GCOV carry **out-of-sample predictive information** about
> Landsat NDVI dynamics that is not already contained in Sentinel-1 —
> and, further, in soil-moisture / weather confounders?

It exists because "NISAR correlates with NDVI" and "NISAR adds predictive
value over the free, operational Sentinel-1" are different claims; the
second is the one that matters for whether NISAR changes monitoring
practice in the Delta. The module is deliberately designed so that a
**null result is a valid, reportable answer** (§6).

## 2. Pre-specified hypotheses

- **H-ML1 (NISAR added value).** On identical rows and folds, the
  S1+NISAR model (ablation C) predicts held-out NDVI dynamics with lower
  RMSE than the Sentinel-1-only model (ablation A):
  ΔRMSE(C−A) < 0 under Leave-One-Site-Out CV.
- **H-ML2 (confounder added value).** Adding SMAP soil moisture, ERA5
  weather, rice share and day-of-year (ablation D) further reduces RMSE
  relative to C: ΔRMSE(D−C) < 0 under LOSO.
- **H-ML0 (null).** If ΔRMSE(C−A) ≥ 0, NISAR features add no out-of-sample
  predictive value beyond Sentinel-1 for this target, season and region.
  H-ML0 is **not** a failure of the module; it is one of its two designed
  outcomes and is reported with the same prominence as H-ML1 (§6).

No other hypotheses will be tested with this module. Feature sets, models,
folds and thresholds below were fixed before the first run; any change
after results are seen must be recorded here with a date and a reason.

## 3. Data and matching

- **Panel.** Per-block tables from steps 02–04 (`per_block_optical_*`,
  `per_block_sentinel1_*`, `per_block_nisar_*`), 500 m blocks, pooled
  across NISAR tracks exactly as in step 05 (track pooling is a known
  limitation, §7).
- **Common support.** A NISAR date enters the ML panel only if it has
  *both* an optical match and a Sentinel-1 match, so all ablations are
  compared on **identical rows**:
  - optical: the step-05 / v1 rule — nearest unused optical date within
    **±4 days**, ties prefer the earlier date (`common.MAX_DATE_GAP_DAYS`);
  - Sentinel-1: same one-to-one rule, **±6 days** (half the 12-day
    Sentinel-1 repeat) — pre-specified here.
- **Confounders (site-date level, as designed in §4.5 of the design doc).**
  SMAP `sm_daily`: nearest valid observation within ±3 days of the NISAR
  date. ERA5: `precip_mm` summed and `t2m_mean_c` averaged over the 12
  days ending on the NISAR date (past data only). Rice share:
  `rice_share_2023` per block (2023 Africa Rice Map; a stratification
  prior, not 2026 truth). Plus day-of-year of the NISAR date.
- **Eligibility guards.** A site enters modelling only with ≥4
  common-support NISAR dates (≥5 for the difference task); pooled rows
  must be ≥3,000. If unmet, the module writes
  `status: "insufficient_data"` with full per-site diagnostics and exits
  0 — it never fabricates a result from an underpowered panel.

## 4. Targets (leakage-aware by construction)

Raw NDVI level is **never** a target: it is dominated by static
site/block identity, so a model could "predict" it by memorising
geography. The two targets are within-block temporal quantities:

1. **NDVI anomaly** — NDVI minus the block's own mean over the matched
   panel (the within transformation of step 05). The centring uses only
   the block's *own outcome series* — never features, never other blocks
   or sites. It defines the estimand (within-block temporal variation);
   it is not a fitted preprocessing step and is therefore computed once,
   before CV, by design.
2. **NDVI first difference** (`d_ndvi`) between consecutive matched
   dates. Time-varying features (both radars, SMAP) enter as first
   differences; window/static confounders enter as levels at the later
   date.

## 5. Models, validation, importance

- **Feature groups** (disjoint, complete; unit-tested):
  Sentinel-1 {`vv_db`, `vh_db`, `vv_minus_vh_db`, `rvi_s1`} ·
  NISAR {`hh_db`, `hv_db`, `hh_minus_hv_db`, `rvi_nisar`
  (= `rvi_from_medians`)} · confounders {`sm_daily`, `precip_12d`,
  `t2m_mean_12d`, `rice_share_2023`, `doy`}.
- **Ablation ladder:** A = S1 only · B = NISAR only · C = S1+NISAR ·
  D = C + confounders. Headline contrasts are the **paired per-fold**
  ΔRMSE / ΔR² of C vs A (H-ML1) and D vs C (H-ML2).
- **Models:** ridge regression (linear baseline) and
  HistGradientBoosting (nonlinear tree model), scikit-learn, fixed
  hyperparameters, seed 20261130 (the frozen-plan seed of step 05).
- **Validation:** **Leave-One-Site-Out CV is primary** — the held-out
  site is entirely unseen, which is the generalisation claim the paper
  makes. Secondary: 5 spatially blocked folds over 2 km super-blocks
  (identical definition to step 05), so no super-block straddles a fold.
  **Random row-wise CV is prohibited** anywhere in this module:
  neighbouring blocks and repeated dates are strongly autocorrelated,
  and random folds would inflate skill.
- **Leakage controls:** median imputation and (for ridge) standardisation
  are sklearn `Pipeline` steps fitted **on training folds only**
  (unit test (a) asserts the fitted scaler/imputer statistics equal the
  training-fold statistics and differ from full-panel statistics);
  LOSO site disjointness is unit test (b); group disjointness/completeness
  is unit test (c). Confounder aggregation (§3) is deterministic per
  (site, date) and fits nothing.
- **Importance:** *grouped* permutation importance — all features of a
  group permuted jointly — computed **on held-out folds only**, for the
  fullest ablation with the tree model. Individual-feature importances
  are not reported (correlated radar channels make them unstable and
  misleading).

## 6. How the results will be worded in the paper

Whichever outcome occurs, the ML section is reported in the Results with
the same structure: panel size, LOSO ΔRMSE/ΔR² for C−A and D−C with
per-fold spread, spatial-CV corroboration, grouped importance.

- **If H-ML1 holds (ΔRMSE(C−A) < 0):** "Adding NISAR GCOV features to a
  Sentinel-1 baseline reduced leave-one-site-out RMSE for within-block
  NDVI anomalies by X% (ΔR² = Y), indicating that NISAR carries
  predictive information about vegetation dynamics in this irrigated
  smallholder system that C-band Sentinel-1 does not."
- **If H-ML0 holds (ΔRMSE(C−A) ≥ 0):** "NISAR features did not improve
  out-of-sample prediction of NDVI dynamics beyond Sentinel-1
  (ΔRMSE = X under leave-one-site-out CV). NISAR's contribution in this
  system is therefore mechanistic rather than predictive [link to RVI
  analysis]: it constrains *why* backscatter evolves over the season,
  even where it does not beat the operational C-band benchmark at
  forecasting NDVI." This wording is pre-agreed: the null is consistent
  with the pre-registered Sentinel-1 benchmark logic of step 05, where
  "no added value" was likewise accepted in advance as reportable.
- **Never** will the module be described as "validating" NISAR, as an
  accuracy assessment against ground truth (there is none for 2026; the
  reference data are triangulated, see GROUND_DATA_AUDIT.md), or as an
  "AI model" for crop monitoring. It is a predictive benchmark against
  an optical proxy target, and the text will say so.

## 7. Limitations (to be stated in the paper)

1. Target is Landsat NDVI — a proxy for canopy dynamics, not field truth.
2. NISAR tracks are pooled (as in step 05); incidence-angle differences
   between tracks are not modelled in this module.
3. SMAP/ERA5 confounders are site-date level (≈9 km / 0.25°), not
   block-level; rice share is a 2023 prior.
4. LOSO with five sites gives five folds; per-fold spread is reported
   and small Δ values near zero will be described as inconclusive, not
   as effects.
5. Provisional GCOV (V1) inputs, per the 2026-11-30 author decision;
   the module re-runs unchanged on Validated products.

## 8. Reproducibility

- `python src/06_ml_benchmark.py` regenerates
  `results/tables/ml_benchmark.json` (per-fold metrics for every
  ablation × model × scheme, paired deltas, grouped importance,
  diagnostics, and the full design block).
- Requires scikit-learn (installed in `.venv`, v1.9.1 at first run;
  `scikit-learn>=1.5` should be added to `requirements.txt` at the next
  requirements update — this module's author did not edit that file).
- First run (2026-11-30, while steps 03/04 were still processing):
  `status = "insufficient_data"` — S0 had 5 NISAR dates but only 1
  common-support date (Sentinel-1 full-season table not yet built), and
  S1–S4 had no NISAR/Sentinel-1 per-block tables yet. This is the guard
  working as designed, not an error.
