# Work Package D — ML Benchmark Expansion (Revision §12)

**Code:** `src/09d_ml_ladder.py` (new; `src/06_ml_benchmark.py` untouched)
**Outputs:** `results/tables/revD_ml_ladder.json` (full per-fold/per-site
metrics), `results/tables/revD_ml_ladder.csv` (flat headline contrasts)
**Frozen files:** not edited. No commit/push made.
**Design discipline:** seed 20261130; ridge α = 1.0; HGB max_iter = 300,
learning_rate = 0.06, max_leaf_nodes = 31 — all identical to src/06;
median imputation and (ridge) scaling are sklearn `Pipeline` steps fitted
on training folds only; no random row-wise CV anywhere; no feature
importance is computed or interpreted in this package.
**Labelling:** steps A–D and LOSO were pre-specified in src/06 /
`docs/ML_MODULE.md`. In the new naming, src/06's "D_full" is step **F**
here (see §2). Steps **E, G, H, the temporal holdout, and the
primary-track-only frame sensitivity are POST HOC** and are labelled as
such wherever they are reported.

---

## 1. Frame audit (Task 1)

### 1a. How 139,662 ML rows arise vs 56,292 primary-panel block-dates

The two numbers count different populations on three independent axes:

| Axis | Primary panel (step 05 / manuscript) | ML frame (src/06, reused here) |
|---|---|---|
| NISAR tracks | primary track only: 129_A (S0, S1, S3, S4), 007_D (S2) — 10 dates/site, 9 at S2 (49 block-date layers) | **all processed tracks pooled**: 129_A + 028_A + 007_D wherever processed |
| Blocks | eligible crop panel only (WorldCover cropland ≥ 50%, common-mask and validity rules): 1,468 / 318 / 1,188 / 1,488 / 1,286 = 5,748 blocks | **no crop-eligibility filter**: every block with a non-NaN matched NDVI enters — 1,600 (S0), 392 (S1), 1,596 (S2), 1,600 (S3), 1,600 (S4) = 6,788 blocks |
| Dates per site | 9–10 primary-track dates | 26 (S0), 20 (S1), 15 (S2), 19 (S3), 26 (S4) common-support NISAR dates = 106 site-dates |

Per-site ML rows (src/06 diagnostics, reproduced exactly by 09d):
S0 40,267; S1 7,568; S2 22,589; S3 28,758; S4 40,480 → **139,662**.
Track contributions (dates × rows): S0 = 129_A 10 × 15,293 + 028_A 7 ×
10,983 + 007_D 9 × 13,991; S1 = 129_A 10 × 3,748 + 028_A 6 × 2,290 +
007_D 4 × 1,530; S2 = 007_D 9 × 13,098 + 028_A 6 × 9,491 (no 129_A);
S3 = 129_A 10 × 15,043 + 007_D 9 × 13,715 (no 028_A); S4 = 129_A 10 ×
15,499 + 028_A 7 × 10,847 + 007_D 9 × 14,134. A NISAR date enters only
with both an optical match (±4 d) and a Sentinel-1 match (±6 d), the
src/06 common-support rule (`build_site_panel`, src/06 lines 186–248).

**Multi-track duplication — exact duplicates: none.** The matcher
(`match_dates`) is one-to-one: each optical date and each Sentinel-1
date is consumed by at most one NISAR date. Verified on the built frame:

- duplicated (site, block, optical_date) rows: **0 of 139,662**;
  multiplicity distribution of (site, block, optical-date) keys:
  {1: 139,662} — every key appears exactly once;
- duplicated (site, block, NISAR date) rows: 0 (src/06 also drops any
  same-date cross-track duplicates at line 226; its diagnostics record
  0 dropped at every site);
- duplicated (site, block, s1_date) rows: 0; optical dates shared across
  tracks: 0 at every site; S1 dates shared across tracks: 0.

So there is **no literal row duplication**. The real dependence problem
is *near*-duplication in time and geometry: the three tracks interleave
at 2–3-day spacing (e.g. S0: 23, 26, 28 June; 5, 8, 10 July; …), so a
block contributes up to 26 highly autocorrelated rows sampling
essentially the same seasonal state at three different incidence
geometries, and — critically for the difference task — **127,909 of
132,874 first-difference pairs (96.3%) join consecutive dates from
different tracks**, i.e. the "change" in those pairs mixes 2–3 days of
phenology with a change of track/geometry. This, not duplication, is
what the primary-track sensitivity in §3 addresses.

**Rows sharing optical dates across series:** within a site, no optical
date is reused across NISAR dates (above). Across sites, calendar
optical dates coincide (sites share the Sentinel-2 overpass calendar),
but blocks are disjoint, so no row-level sharing results. LOSO is
therefore not compromised by optical-date reuse.

### 1b. Leakage audit of the two targets

**NDVI anomaly** (`add_anomaly_target`, src/06 lines 254–265):
`ndvi − mean(ndvi)` where the mean is over the block's own matched
series (groupby (site, block), full season, all pooled tracks).

- *Cross-site leakage under LOSO: none.* The centring uses only the
  held-out block's own outcome series — never features, never other
  blocks or sites. A held-out site's targets are computable without any
  training-site information.
- *But the target is retrospective.* The block mean uses **all matched
  dates of the season, including dates after the row's own date**. A
  model predicting the anomaly at date *t* is therefore predicting a
  quantity that is only defined once the full season has been observed.
  This is a definitional property of the estimand (the within
  transformation), not a fitted-preprocessing leak — but it means the
  anomaly benchmark **must be labelled "retrospective"** in the
  manuscript: it is not, and cannot be presented as, operational or
  prospective forecasting skill.
- The anomaly in the ML frame is centred on the pooled multi-track
  series (up to 26 dates), not on the 9–10 primary-track dates of
  step 05; the two anomalies are different quantities. (In the
  primary-track sensitivity below, the anomaly is recomputed on the
  primary-track series only.)

**First differences** (`make_diff_panel`, src/06 lines 268–288):
`d_ndvi` between consecutive matched dates of the same block; radar and
SMAP features enter as differences over the same pair; window/static
confounders as levels at the later date.

- *No future information in the target or features:* each difference
  uses only its own pair of dates, and the ERA5 window is the 12 days
  *ending on* the NISAR date (past only). The difference target is the
  **clean target for temporal-holdout evaluation**.
- *Caveat (not leakage):* as quantified in §1a, 96.3% of pairs cross
  tracks, so pooled-frame differences conflate temporal change with
  geometry change. On the primary-track frame all pairs are same-track,
  12-day pairs — a different (longer) differencing interval; the two
  difference tasks are not directly interchangeable (§3).

### 1c. Spatially blocked scheme — date leakage: total

The src/06 secondary scheme assigns whole 2 km super-blocks (per site)
to 5 folds (`spatial_splits`, lines 302–320); no super-block straddles a
fold. But folds split **space only, not time**: for every one of the 5
folds, the training and test sets share **all 106 of 106 site-dates**
(and all 26 calendar dates). Every test row's acquisition date — with
its site-date-level SMAP/ERA5 values and its seasonal state — is present
in training on neighbouring super-blocks. The spatial scheme therefore
measures *spatial interpolation within known site-dates*, not transfer
to unseen dates or sites, and its (larger) NISAR increments in the
frozen results are expected under this leakage-by-design. Verdict:
retain only as a clearly-labelled secondary interpolation check; LOSO
remains the primary scheme. (09d does not re-run the spatial scheme;
this audit uses the frozen spatial results plus the overlap counts
above, stored in the JSON `frame_audit`.)

### 1d. Imputation/scaling inside folds — confirmed

`make_pipeline` (src/06 lines 323–338) builds
`Pipeline([SimpleImputer(median), StandardScaler(), Ridge])` and
`Pipeline([SimpleImputer(median), HistGradientBoosting])`;
`run_fold` fits the pipeline on `X.iloc[train_idx]` only and predicts
the test rows. 09d calls the same `make_pipeline`, so the property is
inherited unchanged. Confounder aggregation is deterministic per
(site, date) and fits nothing. No feature selection or hyperparameter
search exists anywhere in either script.

---

## 2. Expanded ladder A–H, LOSO (primary scheme), full frame

Ladder (env = `sm_daily, precip_12d, t2m_mean_12d, rice_share_2023, doy`):
A = S1 · B = NISAR · C = S1+NISAR · D = S1+env · E = NISAR+env ·
F = S1+NISAR+env · G = env only · H = DOY only.

**Machinery check.** Step F is feature-identical to src/06's D_full on
the identical frame and folds. It reproduces the frozen
`ml_benchmark.json` LOSO metrics to machine precision for both tasks
and both models (max |ΔRMSE| over folds: ridge 3.7 × 10⁻¹⁴, HGB 0.0).
The 09d machinery is therefore verified against the frozen run.

### 2.1 NDVI anomaly (retrospective target), LOSO means over 5 sites

| Step | Ridge RMSE | Ridge R² | HGB RMSE | HGB R² |
|---|---|---|---|---|
| A S1 | 0.0999 | 0.214 | 0.0941 | 0.303 |
| B NISAR | 0.1086 | 0.076 | 0.1015 | 0.192 |
| C S1+NISAR | 0.1010 | 0.197 | 0.0900 | 0.363 |
| D S1+env | 0.0896 | 0.360 | 0.0807 | 0.482 |
| E NISAR+env *(post hoc)* | 0.0988 | 0.221 | 0.0895 | 0.365 |
| F S1+NISAR+env (= old D) | 0.0894 | 0.364 | 0.0783 | 0.513 |
| G env only *(post hoc)* | 0.1047 | 0.118 | 0.0935 | 0.302 |
| H DOY only *(post hoc)* | 0.1136 | −0.028 | 0.0970 | 0.242 |

Paired per-site ΔRMSE (negative = second step better):

| Contrast | Ridge | HGB | Per-site (HGB) |
|---|---|---|---|
| **F − D (headline)** | **−0.0002 (ΔR² +0.004)** | **−0.0024 (ΔR² +0.031)** | S0 −0.0039, S1 +0.0013, S2 −0.0046, S3 −0.0034, S4 −0.0013 |
| C − A | +0.0011 (ΔR² −0.017) | −0.0041 (ΔR² +0.060) | S0 −0.0057, S1 +0.0011, S2 +0.0010, S3 −0.0040, S4 −0.0129 |
| D − A | −0.0103 (+0.146) | −0.0134 (+0.179) | negative at all 5 sites |
| F − C | −0.0116 (+0.167) | −0.0117 (+0.150) | negative at 5/5 (ridge), 4/5 (HGB) |
| C − H *(post hoc)* | −0.0127 (+0.225) | −0.0070 (+0.121) | mixed (HGB: + at S0, S1) |
| F − H *(post hoc)* | −0.0242 (+0.393) | −0.0187 (+0.271) | negative at all 5 sites |

**Headline verdict (F − D).** Once Sentinel-1 *and* environmental
covariates are present, NISAR adds essentially nothing for ridge
(ΔRMSE −0.0002, ΔR² +0.004 — a null) and a small, site-inconsistent
amount for HGB (ΔRMSE −0.0024, ΔR² +0.031; NISAR worsens S1). The
environmental group is what carries the ladder: D − A and F − C are an
order of magnitude larger than F − D and consistent across sites.
Notably, env alone with HGB (G, R² 0.302) matches S1 alone (A, 0.303),
and NISAR+env (E, 0.365) ≈ S1+NISAR without env (C, 0.363). The DOY-only
baseline is weak for ridge (R² −0.03) but non-trivial for HGB (0.242):
a flexible model extracts much of the seasonal signal from the calendar
alone, which is why H is the honest floor for the radar steps — C and F
both clear it, F clearly (ΔR² +0.27), C modestly (+0.12, and C is worse
than H at S0 and S1 under HGB on RMSE).

### 2.2 First differences, LOSO means (full frame)

All steps of both models sit at R² between −0.07 and +0.08 (RMSE
0.061–0.065). F − D: ridge −0.0008 (ΔR² +0.026), HGB −0.0001 (+0.008);
C − A: ridge −0.0006, HGB +0.0001. On the pooled frame, *no* feature
set — radars, env, or both — predicts acquisition-to-acquisition NDVI
changes out of site. This null is reported with the same prominence as
any positive result, and §1a supplies a likely structural reason: 96%
of the differenced pairs cross tracks at 2–3-day spacing.

---

## 3. Primary-track-only frame sensitivity (POST HOC)

Frame: primary track per site only (129_A; 007_D at S2), anomaly
recomputed on that series; 62,681 rows (55,893 difference rows).
Steps A, C, D, F only.

| Contrast (anomaly) | Ridge | HGB |
|---|---|---|
| C − A, primary-track frame | +0.0014 (ΔR² −0.022) | −0.0062 (ΔR² +0.092) |
| C − A, full frame (for comparison) | +0.0011 (−0.017) | −0.0041 (+0.060) |
| **F − D, primary-track frame** | **−0.0002 (+0.003)** | **−0.0003 (+0.005)** |
| F − D, full frame | −0.0002 (+0.004) | −0.0024 (+0.031) |

The headline is **stable to the frame**: on the primary-track frame the
F − D increment shrinks further toward zero for HGB (−0.0003 vs
−0.0024) and is unchanged for ridge. Multi-track pooling was, if
anything, flattering NISAR's apparent increment; removing it does not
create an added-value signal. C − A is likewise unchanged in character
(ridge null/negative; HGB small positive).

Difference task on the primary-track frame is *not* null (R² 0.25–0.45;
F − D ridge −0.0022 / HGB −0.0027; C − A ridge −0.0025 / HGB −0.0050) —
but this is a different task, not a contradiction of §2.2: same-track
pairs are 12-day pairs, so the target is 12-day NDVI change rather than
2–3-day cross-geometry change. It shows the pooled-frame difference
null is partly an artefact of cross-track differencing; it does not
rescue an operational claim, because the increments remain small
relative to the env effect (F − C: −0.007 / −0.004).

---

## 4. Temporal holdout sensitivity (POST HOC)

Design: within each site, train on the first ~70% of matched dates
(S0 18/26, S1 14/20, S2 10/15, S3 13/19, S4 18/26), test on the last
~30%, pooled across sites (site held in). Steps A, C, D, F, H.

**Anomaly target — read with the retrospective caveat.** The anomaly
is centred on the full-season block mean, so under a temporal split the
*target itself* is computed with test-period information. These numbers
are therefore an upper-bound-style sensitivity, not a forecasting
evaluation: pooled test R² is negative for ridge at every step and for
HGB at A and C; only env-carrying HGB steps reach positive R² (D 0.253,
F 0.313). F − D: ridge −0.0003, HGB −0.0038 pooled (per-site HGB:
−0.011 S0, −0.014 S1, +0.004 S2, +0.004 S3, −0.003 S4 — inconsistent).

**First differences — the clean temporal target.** All steps are at or
below zero R² on the late-season test period (best: H, −0.117 HGB;
F: −0.109 ridge / −0.113 HGB). F − D: ridge +0.0009, HGB −0.0011;
per-site signs are mixed for both models. Verdict: **no temporal-
holdout evidence that NISAR adds predictive value late in the season**,
for either target; the difference task — the only one free of the
retrospective-target caveat — is uniformly null out of time as it was
out of site.

---

## 5. Suggested manuscript text

### §3.5 (Methods) — additions

> The common-support ML frame (139,662 block-dates) differs from the
> primary panel of Section 3.2 (56,292 block-dates) on three axes: it
> pools all processed NISAR tracks rather than the primary track only,
> it imposes no crop-eligibility restriction (6,788 blocks, versus
> 5,748 eligible crop-panel blocks), and it therefore carries 15–26
> matched dates per site rather than 9–10. The date matcher is
> one-to-one, and we verified that no (block, optical-date) pair is
> duplicated in the frame; the tracks instead interleave at 2–3-day
> spacing, so rows are strongly temporally dependent and 96% of
> first-difference pairs join different tracks (see Supplement).
>
> The NDVI-anomaly target is defined by within-block centring over the
> full matched season. It uses only the block's own outcome series —
> no feature and no other block or site contributes — so
> leave-one-site-out evaluation is free of cross-site target leakage;
> but because the centring uses dates later than the row's own date,
> the anomaly benchmark is **retrospective**: it quantifies
> out-of-sample explanation of within-season variation, not
> operational forecasting skill. The first-difference target uses only
> its own pair of dates and is free of this caveat.

### §4.6 (Results) — replacement/augmentation of the ladder paragraph

> Expanding the ladder to isolate NISAR's increment over Sentinel-1
> *and* environmental covariates (steps E–H and the F − D contrast are
> post hoc; A–D and leave-one-site-out evaluation were pre-specified),
> the headline contrast is F − D: adding NISAR to a Sentinel-1 +
> environmental model changes leave-one-site-out RMSE for the
> (retrospective) NDVI anomaly by −0.0002 (ridge; ΔR² +0.004) and
> −0.0024 (histogram gradient boosting; ΔR² +0.031, with the sign
> reversing at one of five sites). The environmental covariates, not
> either radar, carry the ladder (D − A: ΔR² +0.15 to +0.18; F − C:
> +0.15 to +0.17, consistent across sites), and an environmental-only
> model matches Sentinel-1 alone under the tree model (R² 0.30 both).
> A day-of-year-only baseline reaches R² 0.24 under the tree model,
> confirming that much of the predictable anomaly signal is seasonal;
> the full model F clears that baseline clearly (ΔR² +0.27) and the
> radar-only model C modestly (+0.12). On a primary-track-only frame
> (post hoc sensitivity; 62,681 block-dates), F − D shrinks to
> −0.0002 / −0.0003, so the small full-frame increment is not an
> artefact of multi-track pooling — if anything, pooling flattered it.
> A temporal holdout (post hoc; first ~70% of dates for training)
> gives no contrary evidence: for first differences — the target free
> of the retrospective-centring caveat — every step is at or below
> R² = 0 on the late-season test period and F − D is +0.001 (ridge) /
> −0.001 (HGB). We therefore retain the designed conclusion: in this
> system NISAR's contribution is mechanistic rather than predictive.

### Supplement — per-site metrics table spec

**Table S-new.** For each task (anomaly, first differences) × scheme
(LOSO full frame; LOSO primary-track frame; temporal holdout) × model
(ridge, HGB) × ladder step (A–H as applicable): per-held-out-site (or
per-site test subset, for the temporal split) n_test, RMSE, MAE, R²,
followed by the paired contrasts C − A, F − D, D − A, F − C, C − H,
F − H per site. All values are in `results/tables/revD_ml_ladder.json`
(`results.<scheme>.steps["<step>|<model>"].folds[].per_site_test` and
`results.<scheme>.contrasts`); the flat per-fold contrasts are in
`results/tables/revD_ml_ladder.csv`. Post-hoc elements (E, G, H,
temporal, primary-track) must be flagged in the table footnote.

---

## 6. Limitations of this package

- The spatial-scheme audit (§1c) quantifies date overlap from the
  frame and the src/06 fold construction; the spatial scheme itself
  was not re-run (frozen numbers stand).
- The temporal holdout is a single pooled split (not repeated), by
  design as a sensitivity; per-site test metrics come from the single
  pooled model.
- The primary-track difference task differs from the pooled difference
  task in pair interval (12 d vs 2–3 d) as well as in geometry purity;
  the two cannot be compared as a pure de-duplication contrast.
- Runtime: full grid completed in ~71 min wall (including a VM restart
  absorbed by per-section checkpointing); no component was reduced.
