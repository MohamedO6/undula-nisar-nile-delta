# Revision Work Package B — Statistics (Revision Instructions §§5, 6, 7, 9)

**Status: ALL ANALYSES IN THIS DOCUMENT ARE POST HOC SENSITIVITIES.** None of
them was in the frozen Analysis Plan v2.0; none of them changes any frozen
result, and no frozen file was edited. New code: `src/09b_statistics.py`.
New outputs (all `revB_` prefix): `results/tables/revB_statistics.json`,
`revB_morans_i.csv`, `revB_superblock_sens.csv`, `revB_lodo.csv`,
`revB_ess.csv`, `revB_fisher_handling.csv`, `revB_meta_estimators.csv`,
`revB_gradient_blocks.csv`, `revB_ladder.csv`. Language throughout is
associational; nothing here supports a causal claim about rice, soil
moisture, or irrigation. Attenuation ratios whose unadjusted coefficient is
near zero or changes sign are flagged **non-interpretable** wherever they
occur, and only absolute coefficient changes are reported for them.

**Validation before anything else.** (i) The per-block Spearman machinery
was recomputed independently (grouped-rank implementation) and reproduces
every frozen per-site E1 random-effects estimate and analysed block count
exactly (max |Δρ| = 2 × 10⁻¹⁶ across 15 site × variable combinations).
(ii) The DerSimonian–Laird pooled meta-analysis reproduces the frozen
pooled values exactly (abs diff 0.0 for all six estimands). (iii) The
frozen D2 adjusted formula, refitted inside the ladder code, reproduces
the frozen D2 β_HH and HH attenuation to < 10⁻⁹ at all five sites and
pooled. Every difference reported below is therefore attributable to the
new analysis choice named, not to machinery drift.

Block geometry (confirmed from `src/common.py`): 40 × 40 grid of 500 m
blocks, `block_id = row × 40 + col`, row = `block_id // 40`,
col = `block_id % 40`.

---

## Part 1 — Dependence (§5)

### 1.1 Spatial autocorrelation of the per-block E1 ρ fields (Moran's I)

Rook adjacency on the 40 × 40 grid; permutation test, 999 permutations,
seed 20261130. In every permutation replicate the observed I exceeded all
999 permuted values, so p = 0.001 (the resolution floor) everywhere.

| Site | Variable | Moran's I | n blocks |
|---|---|---|---|
| S0 | HV | 0.396 | 1,468 |
| S0 | HH | 0.330 | 1,468 |
| S0 | RVI | 0.356 | 1,468 |
| S1 | HV | 0.243 | 318 |
| S1 | HH | 0.293 | 318 |
| S1 | RVI | 0.302 | 318 |
| S2 | HV | 0.276 | 1,188 |
| S2 | HH | 0.338 | 1,188 |
| S2 | RVI | 0.369 | 1,188 |
| S3 | HV | 0.402 | 1,488 |
| S3 | HH | 0.397 | 1,488 |
| S3 | RVI | 0.508 | 1,488 |
| S4 | HV | 0.348 | 1,286 |
| S4 | HH | 0.344 | 1,286 |
| S4 | RVI | 0.430 | 1,286 |

**Reading.** Spatial dependence is moderate and universal: I = 0.24–0.51,
strongest for the S3 RVI field (0.51). Neighbouring blocks' seasonal
associations genuinely resemble each other; blocks are not independent
replicates, and any interval that treated them as such would be too
narrow. This is the dependence the 2 km super-block bootstrap exists to
absorb.

### 1.2 Empirical semivariograms (RVI ρ field; HV/HH in the JSON)

Implied correlation (1 − γ(h)/σ²) from 300,000 sampled block pairs per
site:

| Lag (km) | S0 | S1 | S2 | S3 | S4 |
|---|---|---|---|---|---|
| 0.6 | 0.35 | 0.27 | 0.34 | 0.49 | 0.43 |
| 1.1 | 0.18 | 0.17 | 0.26 | 0.44 | 0.31 |
| 1.5 | 0.18 | 0.18 | 0.19 | 0.34 | 0.23 |
| 2.0 | 0.11 | 0.20 | 0.25 | 0.31 | 0.30 |
| 2.9 | 0.12 | 0.10 | 0.17 | 0.23 | 0.25 |
| 3.9 | 0.06 | 0.04 | 0.14 | 0.15 | 0.29 |
| 5.2 | 0.05 | 0.02 | 0.12 | 0.09 | 0.24 |
| 6.9 | −0.00 | 0.04 | 0.03 | 0.05 | 0.22 |
| 9.2 | −0.04 | 0.04 | −0.05 | −0.03 | 0.17 |

**Practical range.** Correlation decays to ≈ 0.1 by ~3–4 km and to ≈ 0 by
~7 km at S0–S3 — a practical range of roughly **4–6 km**. S4 is the
exception: correlation persists at 0.17–0.29 out to 9 km, consistent with
a smooth site-scale trend in the S4 ρ field rather than short-range
patchiness. A 2 km super-block therefore captures the bulk of the
short-range dependence but does not span the full practical range; the
4 km sensitivity in §1.3 is the honest bound on what that choice costs.

### 1.3 Super-block bootstrap sensitivity (site-median E1, 2,000 replicates, seed 20261130)

Same replicate count and seed policy as the frozen analysis; only the
resampling unit changes (1 km = 2 × 2 blocks, 2 km = 4 × 4, 4 km = 8 × 8).
CI widths:

| Site | Var | Median ρ | Width 1 km | Width 2 km (frozen) | Width 4 km |
|---|---|---|---|---|---|
| S0 | HV | 0.600 | 0.041 | 0.060 | 0.085 |
| S0 | HH | 0.817 | 0.024 | 0.030 | 0.039 |
| S0 | RVI | −0.818 | 0.042 | 0.067 | 0.109 |
| S1 | HV | 0.551 | 0.092 | 0.085 | 0.073 |
| S1 | HH | 0.709 | 0.064 | 0.067 | 0.085 |
| S1 | RVI | −0.709 | 0.133 | 0.171 | 0.321 |
| S2 | HV | 0.533 | 0.050 | 0.067 | 0.095 |
| S2 | HH | 0.467 | 0.067 | 0.088 | 0.131 |
| S2 | RVI | −0.300 | 0.107 | 0.167 | 0.248 |
| S3 | HV | 0.650 | 0.033 | 0.048 | 0.085 |
| S3 | HH | 0.833 | 0.012 | 0.024 | 0.033 |
| S3 | RVI | −0.717 | 0.083 | 0.121 | 0.186 |
| S4 | HV | 0.770 | 0.024 | 0.024 | 0.048 |
| S4 | HH | 0.673 | 0.030 | 0.047 | 0.073 |
| S4 | RVI | 0.685 | 0.030 | 0.030 | 0.036 |

(Full intervals in `revB_superblock_sens.csv`. The recomputed 2 km
intervals match the frozen panel-audit intervals, e.g. S0 HV [0.574,
0.633] here vs [0.576, 0.633] frozen.)

**Verdict on 2 km.** The choice is defensible but not free. Moving from
1 km to 2 km widens intervals by a factor of ~1.3–1.6; moving from 2 km to
4 km widens them by a further ~1.3–1.9 (up to ~2.6 for the S2/S3 RVI
fields, whose variogram ranges are longest among S0–S3). No median changes
sign and no qualitative conclusion moves at any block size. The frozen
2 km intervals should be read as the middle of a plausible range, with
the 4 km widths (≈ 0.04–0.32) as the conservative bound. S1 HV is
non-monotone in width (0.092 / 0.085 / 0.073): at 318 blocks the panel is
sparse, few distinct super-blocks exist at 4 km, and the interval is
discreteness-dominated — a small-panel artefact, not evidence that larger
blocks reduce uncertainty.

**Addendum (inference fix, 2026-12-01).** The 4 km widths above are
now also presented in the main text (§3.2, §4.2, Table 2 caption) as
the explicitly labelled conservative bound alongside the frozen 2 km
intervals, and the sensitivity is extended to 6 km super-blocks
(12 × 12 blocks; `src/10_superblock_6km.py`, same machinery, 2,000
replicates, seed 20261130; `revB_superblock_6km.csv`). A 6 km interval
is computed only where a panel spans ≥ 10 distinct 6 km super-blocks:
S0, S2, S3 and S4 span all 16 and are computed for every variable
(widths 0.033–0.286; ≈1.2–2.8 × the frozen 2 km widths; no sign
changes); S1's 318 blocks occupy only **5** distinct 6 km
super-blocks, so S1 is not computed at 6 km — its sensitivity stops
at 4 km, where its intervals are already discreteness-dominated (the
artefact above). Table S21 carries the 6 km column.

### 1.4 Leave-one-date-out (LODO)

Site E1 random-effects ρ recomputed dropping each primary-track date in
turn. Max |Δρ| per site × variable (flag threshold 0.05):

| Site | Var | Base RE ρ | Max \|Δρ\| | Date dropped | Flag |
|---|---|---|---|---|---|
| S0 | HV | 0.590 | 0.058 | 2026-08-10 | ⚠ |
| S0 | HH | 0.802 | 0.031 | 2026-08-10 | |
| S0 | RVI | −0.717 | 0.029 | 2026-08-10 | |
| S1 | HV | 0.571 | 0.059 | 2026-10-21 | ⚠ |
| S1 | HH | 0.703 | 0.057 | 2026-08-22 | ⚠ |
| S1 | RVI | −0.567 | 0.047 | 2026-07-17 | |
| S2 | HV | 0.521 | 0.082 | 2026-06-26 | ⚠ |
| S2 | HH | 0.457 | 0.097 | 2026-06-26 | ⚠ |
| S2 | RVI | −0.232 | 0.099 | 2026-07-20 | ⚠ |
| S3 | HV | 0.652 | 0.053 | 2026-06-23 | ⚠ |
| S3 | HH | 0.826 | 0.017 | 2026-09-27 | |
| S3 | RVI | −0.660 | 0.046 | 2026-06-23 | |
| S4 | HV | 0.773 | 0.052 | 2026-09-27 | ⚠ |
| S4 | HH | 0.675 | 0.068 | 2026-09-27 | ⚠ |
| S4 | RVI | 0.677 | 0.047 | 2026-10-21 | |

**Reading.** No single date is decisive: no site estimate changes sign
under any single-date deletion, and the largest movement anywhere is
0.099. Influence is nevertheless real and concentrated: S2 (the 9-date
descending-track site) shows the three largest values (0.082–0.099), and
the peak-season date 2026-08-10 is the most influential date at S0. With
only 9–10 dates, each date carries ~10% of the temporal information;
movements of 0.05–0.10 under deletion are the expected scale, and they
are small relative to the between-site differences the paper interprets.

### 1.5 Effective sample size: nominal vs temporal vs spatial

Temporal ESS uses the frozen AR(1) method (panel ESS = blocks × mean
T_eff). Spatial ESS uses a Moran's-I design effect on the ρ field,
n_eff = n(1 − I)/(1 + I), applied to blocks; the combined column
multiplies the two (an approximation — temporal and spatial design
effects are not strictly separable, and the combined figure is a
conservative order-of-magnitude, not an exact count).

| Site | Var | Nominal block-dates | Temporal ESS | Spatial-eff. blocks | Combined ESS |
|---|---|---|---|---|---|
| S0 | HV | 14,680 | 2,434 | 636 | 1,054 |
| S0 | HH | 14,680 | 2,434 | 739 | 1,225 |
| S0 | RVI | 14,680 | 2,434 | 697 | 1,156 |
| S1 | HV | 3,180 | 641 | 193 | 390 |
| S1 | HH | 3,180 | 641 | 174 | 351 |
| S1 | RVI | 3,180 | 641 | 170 | 344 |
| S2 | HV | 10,692 | 3,607 | 674 | 2,048 |
| S2 | HH | 10,692 | 3,607 | 588 | 1,785 |
| S2 | RVI | 10,692 | 3,607 | 548 | 1,663 |
| S3 | HV | 14,880 | 3,204 | 635 | 1,367 |
| S3 | HH | 14,880 | 3,204 | 643 | 1,384 |
| S3 | RVI | 14,880 | 3,204 | 485 | 1,045 |
| S4 | HV | 12,860 | 2,599 | 622 | 1,257 |
| S4 | HH | 12,860 | 2,599 | 628 | 1,269 |
| S4 | RVI | 12,860 | 2,599 | 512 | 1,036 |

**Reading.** The honest information content of a site panel is roughly
**one order of magnitude below** its nominal block-date count: e.g. S0's
14,680 block-dates carry ≈ 1,050–1,230 effective block-date contrasts
once the AR(1) temporal design effect (T_eff ≈ 1.66 of 10 dates) and the
spatial design effect (≈ 43–50% of blocks) are both applied. The frozen
paper already reported the temporal step; the spatial step roughly
halves it again. None of the paper's conclusions rests on the nominal
counts, but the combined ESS is the number a reader should hold in mind.

### 1.6 Methods note — Fisher-z for Spearman ρ from n = 9–10 series (§3.2)

*What the frozen code does* (`fisher_summary`, `src/05b_panel_audit.py`).
Each block's ρ_b is transformed z_b = arctanh(ρ_b) and assigned sampling
variance v_b = 1/(n_b − 3), where n_b is the block's number of matched
dates (9–10 on the primary panels; the floor `max(n − 3, 1)` guards
short series). A DerSimonian–Laird random-effects mean over blocks uses
weights 1/(v_b + τ²); the reported interval is μ ± 1.96·SE on the z
scale, back-transformed.

*Suitability.* The 1/(n − 3) variance is the Fisher approximation derived
for the Pearson correlation under bivariate normality. For Spearman
coefficients it is an approximation in two ways: the rank correlation's
sampling variance is slightly larger (a factor ≈ 1.06/(n − 3) is the
classical correction), so the frozen variances are optimistic by ≈ 6% in
variance (≈ 3% in SE) per block; and with n = 9–10 the attainable ρ
values form a coarse discrete grid, so z_b is discrete and skewed near
the extremes rather than Gaussian. Both effects are second-order here
because (i) the per-block variances enter only as weights and as the
within component of a random-effects summary whose τ² (0.03–0.86)
dominates v_b (0.14–0.17) for RVI and is comparable for HH/HV, and
(ii) the headline interval for the median is the super-block bootstrap,
which makes no distributional assumption about z_b. The Fisher-z summary
is retained as a location estimate; its nominal interval should not be
read as exact at n = 9–10.

*Ties and constant series.* Spearman coefficients are computed on average
ranks (scipy `spearmanr`, via `p05.spearman`), so tied NDVI or backscatter
values — common in short series — are handled by midranks and shrink |ρ|
toward zero. A block whose radar or NDVI series is constant (zero
rank variance) returns no coefficient and is excluded.

*Extreme values.* `fisher_summary` excludes |ρ_b| ≥ 0.999 before
transformation (arctanh diverges at ±1). Counts, from the recomputation
(which reproduces the frozen analysed counts exactly):

| Site | Var | Panel blocks | ρ undefined (constant/incomplete) | \|ρ\| ≥ 0.999 excluded | Analysed |
|---|---|---|---|---|---|
| S0 | HV | 1,468 | 0 | 0 | 1,468 |
| S0 | HH | 1,468 | 0 | 1 | 1,467 |
| S0 | RVI | 1,468 | 0 | 11 | 1,457 |
| S1 | all | 318 | 0 | 0 | 318 |
| S2 | HV/HH/RVI | 1,188 | 0 | 1 each | 1,187 |
| S3 | HH | 1,488 | 0 | 3 | 1,485 |
| S3 | RVI | 1,488 | 0 | 5 | 1,483 |
| S4 | all | 1,286 | 0 | 0 | 1,286 |

So the small gaps between panel block counts and analysed block counts
in Table 2 are **entirely** the ±1-exclusion (22 block-variables in
total, all of them perfectly concordant series, 11 of them S0 RVI); no
block was lost to a constant series on the primary panels. Excluding the
most extreme concordant blocks is mildly conservative for |ρ| and
immaterial at these counts (≤ 0.75% of any panel).

---

## Part 2 — Meta-analysis estimator comparison (§6)

Pooled E1 across the five sites, recomputed from the frozen per-site
Fisher-z estimates and SEs. DL reproduces the frozen pooled values
**exactly** (validation row). REML and Paule–Mandel (PM) τ², each with a
standard normal CI, a Hartung–Knapp (HK) adjusted CI (t₄), and a 95%
prediction interval (PI, t₃, μ ± t·√(τ² + SE²)):

| Estimand | Est. | τ² | Pooled ρ | Normal 95% CI | HK 95% CI | 95% PI |
|---|---|---|---|---|---|---|
| E1 HV | DL | 0.034 | 0.631 | [0.523, 0.719] | [0.481, 0.745] | [0.098, 0.883] |
| E1 HV | REML | 0.031 | 0.631 | [0.529, 0.715] | [0.481, 0.745] | [0.130, 0.875] |
| E1 HV | PM | 0.031 | 0.631 | [0.529, 0.715] | [0.481, 0.745] | [0.131, 0.875] |
| E1 HH | DL | 0.080 | 0.713 | [0.568, 0.815] | [0.507, 0.842] | [−0.094, 0.955] |
| E1 HH | REML | 0.072 | 0.713 | [0.577, 0.811] | [0.507, 0.842] | [−0.045, 0.950] |
| E1 HH | PM | 0.072 | 0.713 | [0.577, 0.811] | [0.507, 0.842] | [−0.045, 0.950] |
| E1 RVI | DL | 0.840 | −0.336 | [−0.819, 0.425] | [−0.841, 0.481] | [−0.998, 0.993] |
| E1 RVI | REML | 0.495 | −0.336 | [−0.747, 0.261] | [−0.841, 0.481] | [−0.993, 0.971] |
| E1 RVI | PM | 0.494 | −0.336 | [−0.747, 0.261] | [−0.841, 0.481] | [−0.993, 0.971] |
| DA HV | DL | 0.029 | 0.466 | [0.341, 0.576] | [0.246, 0.641] | [−0.090, 0.801] |
| DA HV | REML | 0.042 | 0.466 | [0.314, 0.594] | [0.245, 0.641] | [−0.204, 0.839] |
| DA HV | PM | 0.042 | 0.466 | [0.314, 0.595] | [0.245, 0.641] | [−0.205, 0.839] |
| DA HH | DL | 0.031 | 0.534 | [0.415, 0.636] | [0.360, 0.673] | [−0.014, 0.836] |
| DA HH | REML | 0.031 | 0.534 | [0.415, 0.636] | [0.360, 0.673] | [−0.016, 0.836] |
| DA HH | PM | 0.031 | 0.534 | [0.415, 0.636] | [0.360, 0.673] | [−0.016, 0.836] |
| DA RVI | DL | 0.160 | −0.133 | [−0.450, 0.214] | [−0.500, 0.275] | [−0.910, 0.851] |
| DA RVI | REML | 0.112 | −0.133 | [−0.403, 0.159] | [−0.500, 0.275] | [−0.862, 0.776] |
| DA RVI | PM | 0.112 | −0.133 | [−0.403, 0.159] | [−0.500, 0.275] | [−0.862, 0.776] |

(DA = double-anomaly E1. Full values in `revB_meta_estimators.csv`.)

**Verdict — the pooled story does not move.** Pooled point estimates are
identical to three decimals under all three τ² estimators for HH, HV and
both double-anomaly channels, and identical for RVI (−0.336). REML and PM
agree with each other everywhere. The only estimator-sensitive quantity
is the RVI τ² itself: DL gives 0.84 against REML/PM 0.49 — DL is the
outlier, and the frozen RVI normal CI [−0.82, 0.42] is correspondingly
the widest of the three; under REML/PM it narrows to [−0.75, 0.26]
without changing any interpretation. Hartung–Knapp adjustment widens
every interval materially (e.g. HH [0.51, 0.84] vs [0.57, 0.81]) and is
the interval we recommend reporting alongside the frozen one at k = 5.
The prediction intervals are the sobering part: for HH the 95% PI is
[−0.09, 0.95] (DL), so a sixth Delta site could plausibly show a near-zero
HH association; for RVI the PI spans essentially the whole scale, which
formalises what the paper already says — the pooled RVI mean is not a
transportable quantity, because the sign of the RVI association is
site-dependent. The frozen leave-one-site-out analysis (Supplementary
Table S17; pooled E1 ranges HH 0.68–0.76, HV 0.59–0.66, RVI −0.57 to
−0.21) is referenced, not redone, and is consistent with these intervals.

---

## Part 3 — The RVI–rice relationship, continuous (§7)

Post hoc. Per-block RVI ρ (primary track; 5,731 blocks with |ρ| < 0.999)
merged with block rice_share_2023. Model: Fisher-z(ρ) ~ rice + rice² +
site fixed effects, OLS on per-block z. Uncertainty: **2 km super-block
bootstrap, 500 replicates** (resampling super-blocks; percentile
intervals). All language is associational: rice share is a 2023
historical stratification prior, and no fitted value below is an effect
of rice.

### 3.1 Fitted gradient

Coefficients (z scale): rice −0.482 [−0.810, −0.153]; rice² +0.104
[−0.286, +0.529] — the quadratic term is not resolved; the fitted curve
is monotone decreasing over [0, 1] but its curvature is undetermined.
Fitted ρ (averaged over the five site fixed effects, i.e. an
equal-site-weighted prediction):

| Rice share | Fitted ρ | Bootstrap 95% CI |
|---|---|---|
| 0.00 | −0.220 | [−0.279, −0.160] |
| 0.25 | −0.325 | [−0.377, −0.276] |
| 0.50 | −0.413 | [−0.462, −0.358] |
| 0.75 | −0.483 | [−0.543, −0.409] |
| 1.00 | −0.538 | [−0.644, −0.388] |

The continuous fit broadly corroborates the frozen three-stratum D1
contrast (rice-dominant −0.66, mixed −0.41, low-rice −0.13) but with two
refinements: the fitted value at rice = 0 is already negative (−0.22),
because the fixed effects absorb sites (notably S3) whose low-rice blocks
are themselves strongly negative; and the fitted value at rice = 1
(−0.54) is weaker than the frozen rice-dominant stratum estimate
(−0.66), because the stratum estimate is dominated by S0 blocks (see
§3.4) while the fixed-effects fit averages sites equally at the
prediction step.

### 3.2 Within-site vs between-site decomposition (Mundlak)

z ~ (rice − site-mean rice) + site-mean rice (no site fixed effects, so
both components are identified):

| Component | Coefficient (z per unit rice share) |
|---|---|
| Within-site (block deviation from its site mean) | −0.400 |
| Between-site (site mean rice share) | −1.665 |

Both components are negative, but the between-site gradient is about
four times the within-site gradient. The association therefore operates
at both scales, and the pooled gradient is carried disproportionately by
differences between sites — exactly the pattern that makes a causal
reading impermissible, since site means differ in many other respects
(soils, land history, geometry) besides rice share.

### 3.3 Leave-one-site-out on the gradient

| Dropped | β_rice | β_rice² | Fitted ρ at rice 0 | Fitted ρ at rice 1 | Contrast (0 − 1) |
|---|---|---|---|---|---|
| none | −0.482 | +0.104 | −0.220 | −0.538 | 0.318 |
| S0 | −0.082 | −0.490 | −0.116 | −0.597 | 0.481 |
| S1 | −0.576 | +0.278 | −0.178 | −0.444 | 0.267 |
| S2 | −0.614 | +0.228 | −0.224 | −0.546 | 0.323 |
| S3 | −0.381 | +0.012 | −0.105 | −0.442 | 0.337 |
| S4 | −0.708 | +0.323 | −0.436 | −0.692 | 0.256 |

**Reading.** The direction and approximate magnitude of the gradient are
stable: the rice-0-to-rice-1 fitted contrast stays within 0.26–0.48 in
every deletion. The *shape* is not stable: dropping S0 flips the
decomposition between the linear and quadratic terms (β_rice −0.08,
β_rice² −0.49), because S0 holds 63% of all rice-dominant blocks and
anchors the high-rice end. Dropping S3 raises the low-rice end (−0.22 →
−0.11), confirming that S3's low-rice blocks pull the pooled low end
down. Dropping S4 shifts the whole curve down (its positive fixed effect
leaves the average), steepening neither end preferentially. No single
site creates the gradient; S0 and S3 each shape one end of it.

### 3.4 Weighting and composition

*Equal-site-weight vs block-weight.* Refitting with each site weighted
equally (weights ∝ 1/n_site) gives fitted ρ: rice 0 → −0.222, 0.25 →
−0.304, 0.50 → −0.400, 0.75 → −0.505, 1.00 → −0.611. The low end is
unchanged; the high end steepens (−0.61 vs −0.54), because block
weighting lets S0's 682 rice-dominant blocks dominate the high end while
equal weighting gives S3/S4's few high-rice blocks (23 and 56) their
site's full voice. The gradient is not a weighting artefact.

*Composition of the pooled strata* (blocks; share of stratum in
parentheses):

| Stratum | S0 | S1 | S2 | S3 | S4 | Total |
|---|---|---|---|---|---|---|
| Low-rice (< 0.2) | 232 (7%) | 33 (1%) | 640 (20%) | 1,305 (40%) | 1,019 (32%) | 3,229 |
| Mixed (0.2–0.5) | 543 (38%) | 74 (5%) | 439 (31%) | 155 (11%) | 211 (15%) | 1,422 |
| Rice-dominant (≥ 0.5) | 682 (63%) | 211 (20%) | 108 (10%) | 23 (2%) | 56 (5%) | 1,080 |

*How much of the pooled stratum contrast is composition?* On the z
scale, the pooled rice-dominant-minus-low-rice contrast is −0.650. The
mean of the within-site contrasts (sites having both strata) is −0.282.
The difference, −0.368, is the between-site composition component:
**≈ 57% of the pooled three-stratum contrast reflects which sites
contribute which strata, not a within-site gradient.** The pooled D1
gradient as printed in the frozen paper is real but majority-composition
in origin; the within-site gradient (−0.28 z, and the −0.40 within
coefficient of §3.2) is the component that survives site adjustment.
Both numbers should travel together in the revision.

---

## Part 4 — Covariate ladder for D2 (§9)

Post hoc. MixedLM NDVI ~ HV + HH with block random intercepts, refitted
under a cumulative ladder: **M0** unadjusted; **M1** + SMAP soil
moisture; **M2** + weather (12-day antecedent precipitation, ERA5 2 m
temperature); **M3** + rice share; **M4** + HV × rice interaction. The
frozen adjusted model is M1 + (precip) + M3 + M4 **without** temperature;
it is refitted separately as the verification row and reproduces the
frozen D2 exactly (β_HH and attenuation agree to < 10⁻⁹ at every scope),
so every M4-vs-frozen difference below is attributable to the added
temperature term alone.

### 4.1 β_HH by step (attenuation vs M0 in parentheses)

| Scope | M0 | M1 +SMAP | M2 +weather | M3 +rice | M4 +HV×rice | Frozen adj. |
|---|---|---|---|---|---|---|
| S0 | 0.0602 | 0.0423 (0.30) | 0.0299 (0.50) | 0.0291 (0.52) | 0.0288 (0.52) | 0.0275 (0.543) |
| S1 | 0.0723 | 0.0655 (0.09) | 0.0259 (0.64) | 0.0235 (0.68) | 0.0219 (0.70) | 0.0239 (0.670) |
| S2 | 0.0206 | 0.0549 (−1.66) | 0.0031 (0.85) | 0.0033 (0.84) | 0.0027 (0.87) | 0.0513 (−1.485) |
| S3 | 0.0481 | 0.0389 (0.19) | 0.0246 (0.49) | 0.0243 (0.50) | 0.0243 (0.50) | 0.0334 (0.306) |
| S4 | −0.00005 | 0.0029 (**n.i.**) | 0.0035 (**n.i.**) | 0.0034 (**n.i.**) | 0.0032 (**n.i.**) | 0.0028 (**n.i.**) |
| Pooled | 0.0375 | 0.0364 (0.03) | 0.0215 (0.43) | 0.0208 (0.44) | 0.0212 (0.44) | 0.0365 (0.028) |

**n.i. = non-interpretable ratio** (β_unadj ≈ 0 at S4; only Δβ is
meaningful there: +0.0032 from M0 to M4). Full β_HV, Δβ and n per step
are in `revB_ladder.csv`; β_HV headlines: at S0, β_HV changes sign
(−0.0159 → +0.0063 at M4), so its "attenuation" of 1.40 is a sign change,
not an attenuation, and is non-interpretable as a ratio; at S3, β_HV,unadj
= +0.0010 ≈ 0, so all S3 HV ratios are non-interpretable (Δβ_HV = +0.0317
at M4); pooled β_HV rises (0.0182 → 0.0242; ratio −0.33, i.e. no
attenuation).

### 4.2 What the ladder shows

1. **SMAP alone attenuates little except at S0.** The M1 step accounts
   for 0.30 of attenuation at S0, 0.19 at S3, 0.09 at S1, 0.03 pooled —
   and *negative* attenuation at S2 (β_HH rises from 0.0206 to 0.0549).
   The frozen narrative in which the combined adjustment attenuates HH
   is not a SMAP-only story at most sites.
2. **The weather step does most of the work.** Adding precipitation and
   temperature moves attenuation from 0.30 → 0.50 (S0), 0.09 → 0.64
   (S1), 0.19 → 0.49 (S3) and 0.03 → 0.43 (pooled). Rice share and the
   interaction (M3, M4) add ≤ 0.02 everywhere. Because the seasonal
   covariates are mutually collinear proxies of the seasonal cycle
   (§4.4), this step cannot be read as "weather explains it" either; it
   shows that the HH coefficient is sensitive to *which* seasonal
   covariates are conditioned on.
3. **The pooled frozen attenuation (0.028) is not robust.** With
   temperature included, the pooled M4 attenuation is 0.44. The frozen
   pooled "no row matched" decision-table outcome stands (it applies the
   frozen model as written), but the revision must not describe the
   pooled attenuation as stably near zero: it is 0.03 or 0.44 depending
   on one covariate. Conversely, S0's attenuation is comparatively
   stable (0.52 ladder vs 0.543 frozen).
4. **S2 is specification-unstable in both directions.** SMAP-only
   adjustment strengthens β_HH (attenuation −1.66, consistent with the
   frozen −1.485); adding weather collapses β_HH to ≈ 0.003 (attenuation
   +0.87). No single attenuation number summarises S2; the coefficient
   path is the result.
5. **A sample caveat on the M0 → M1 step.** SMAP is missing on roughly
   half the NISAR dates at several sites, so M1–M4 are fitted on fewer
   block-dates than M0 (S0: 14,027 → 7,322; S1: 3,081 → 1,841; pooled:
   53,386 → 32,451; S2 is complete: 9,816 throughout). Part of the
   M0 → M1 coefficient movement therefore reflects the SMAP-observed
   subsample of dates, not adjustment per se. Steps M1 → M4 share one
   sample and are cleanly comparable.

### 4.3 Unique site-date support and covariate provenance

SMAP, precipitation and temperature vary only at site-date level. The
unique site-date observations supporting them are **10 (S0), 10 (S1),
9 (S2), 10 (S3), 10 (S4) — 49 in total** — and the SMAP-observed subset
of NISAR dates is smaller still: 5/10 (S0), 6/10 (S1), 9/9 (S2), 6/10
(S3), 4/10 (S4). Thousands of block-dates repeat these ≤ 10 values per
site; the effective information for every site-date coefficient in the
ladder is those ≤ 10 numbers, and the ladder's step attributions inherit
that limit.

*SMAP node composition (from Work Package A, `revA_smap_ampm.json`).*
The `sm_daily` covariate is defined as AM-preferred, but on the actual
NISAR acquisition dates it is realised as **PM-only at S0, S1 and S4**
(zero AM retrievals on those dates), **AM-only at S3**, and **mixed at
S2**, because the two overpasses fall on largely disjoint days. An
AM-only D2 variant is therefore **not estimable at S0, S1 or S4** and was
not attempted. Over the full season, AM retrievals run wetter than PM by
+0.013 (S2) to +0.026 m³/m³ (S3) in unpaired daily means (+0.048 paired
at S3; S4 ≈ −0.001), so the realised node mixture is a small but real
provenance difference between sites' covariates. Additionally, SMAP
retrieval-quality flags were never applied in `src/02b_confounders.py`
(only fill-value and > 1 filtering): the covariate is a median of valid
pixels without quality screening, and standing-water/coastal
contamination cannot be excluded — one more reason the SMAP step is a
consistency check, not a measurement of field soil moisture.

### 4.4 Collinearity diagnostics

Variance inflation factors among the seasonal covariates, computed at
the honest (site-date) level, n = 49 unique site-dates:

| Covariate | VIF (site-date level) | VIF (panel level, with rice) |
|---|---|---|
| SMAP soil moisture | 3.04 | 1.07 |
| Precip (12-day) | 1.98 | 1.58 |
| Temperature (2 m) | 2.07 | 1.49 |
| Day of year | 5.35 | — |
| Rice share | — | 1.03 |

Site-date correlations: SMAP–DOY −0.76; precip–DOY +0.63; t2m–DOY
−0.62; precip–t2m −0.59; SMAP–precip −0.30; SMAP–t2m +0.25. Collinearity
is moderate, not degenerate (all VIF < 6), but the seasonal covariates
share a strong common cycle (DOY VIF 5.35), which is precisely why the
ladder's per-step attribution (§4.2) is indicative rather than separable,
and why panel-level VIFs (≈ 1.0–1.6, diluted by block repetition) would
be misleading if reported alone. Rice share is essentially orthogonal
to the seasonal covariates (VIF 1.03), consistent with its negligible
ladder steps.

### 4.5 Bootstrap: replicates achieved and convergence

**Extended run (inference fix, 2026-12-01; supersedes the time-boxed
run below the table).** The original revision run was time-boxed
(600 s per site, 900 s pooled; seed 7 as in the frozen D2) and
achieved only 24 pooled / 60–202 per-site replicates. The approved
inference fix reran the **identical** bootstrap — same estimand
(M4 full-ladder HH attenuation), same resampling unit (2 km
super-blocks), same model pair and fit code
(`src/10_ladder_bootstrap_ext.py`, importing `fit_mixedlm_spec` and
`LADDER` from this work package's script) — at **600 successful
replicates per scope**, parallelised over seed-offset chunks
(chunk k seed = 7 + 1009·k; chunk 0 therefore continues the original
seed-7 stream, and its early checkpoints reproduce the original
run's exactly: S1 width at n = 10 is 0.516 and S2's is 0.758 in
both). Chunks were combined in index order by
`src/10b_combine_ladder_bootstrap.py`; the full distributions and
checkpoint intervals are recorded in
`revB_ladder_bootstrap_convergence.{csv,json}`. A VM service restart
killed the first supervisor mid-run; no replicates were lost
(per-replicate flush; zero failed replicates in the entire run) and
the remainders were completed as top-up chunks with the next seed
indices (`logs/bootstrap_ext/RESTART_NOTE.txt`). S4 was **not**
rerun: its ratio is non-interpretable at any replicate count.

| Scope | Reps (all OK) | M4 attenuation 95% CI (600 reps) | CI width at n = 100 / 200 / 300 / 500 / 600 |
|---|---|---|---|
| S0 | 600 | [0.458, 0.582] | 0.104 / 0.111 / 0.118 / 0.121 / 0.123 |
| S1 | 600 | [0.373, 0.873] | 0.508 / 0.490 / 0.503 / 0.499 / 0.500 |
| S2 | 600 | [0.601, 1.292] | 0.831 / 0.843 / 0.844 / 0.757 / 0.691 |
| S3 | 600 | [0.428, 0.573] | 0.143 / 0.141 / 0.150 / 0.148 / 0.145 |
| S4 | — (not rerun) | [−31.6, +49.7] at 71 reps (**n.i.**) | — |
| Pooled | 600 | [0.387, 0.495] | 0.108 / 0.117 / 0.111 / 0.107 / 0.108 |

**Convergence reading.** Widths at the 500-replicate checkpoint are
within 10% of the final widths at every scope (S0 1.4%, S1 0.3%,
S3 1.6%, pooled 1.0%; S2 9.6%, the least converged — its heavy-tailed
ratio distribution kept narrowing slowly, 0.844 at n = 300 to 0.691
at n = 600, without any change in what the interval says). Every
time-boxed interval from the original run is **nested within** its
extended counterpart (S0 [0.464, 0.570] ⊂ [0.458, 0.582]; S1
[0.376, 0.865] ⊂ [0.373, 0.873]; S2 [0.609, 1.241] ⊂ [0.601, 1.292];
S3 [0.429, 0.565] ⊂ [0.428, 0.573]; pooled [0.405, 0.469] ⊂
[0.387, 0.495]), so no attenuation reading changes. The extension
mattered most exactly where the original run was thinnest: the
pooled interval's width nearly doubled (0.064 → 0.108), i.e. the
24-replicate interval was Monte-Carlo-optimistic — but it still
excludes the frozen pooled attenuation (0.028) by a wide margin, so
the §4.2 non-robustness conclusion (frozen 0.028 vs full-ladder
≈ 0.44) is unchanged and now rests on a demonstrated-converged
interval. S1's interval remains wide at every replicate count
because the panel is small, not because of Monte Carlo noise. S2's
M4 interval still excludes the frozen-formula value (−1.485)
entirely — the bootstrap quantifies the M4 model, and the
M4-vs-frozen gap at S2 is the temperature term (§4.2, point 4), not
bootstrap noise. S4's width *grows* with replicates in the original
run, the signature of a ratio with a near-zero denominator: it is
reported as non-interpretable at any replicate count.

---

## Part 5 — Suggested manuscript text (post hoc; paper voice)

> **Suggested text — §3.2 (dependence and effective sample size).**
> "Per-block association fields are spatially autocorrelated at every
> site (Moran's I = 0.24–0.51 across variables and sites, rook adjacency,
> permutation p ≤ 0.001), and empirical semivariograms of the ρ fields
> decay to ≈ 0.1 at 3–4 km with a practical range of roughly 4–6 km
> (post hoc). The 2 km super-block bootstrap therefore captures the bulk
> of the short-range dependence; a post hoc sensitivity at 1 km and 4 km
> block sizes widened or narrowed the median intervals by up to a factor
> of ≈ 2 (widest at 4 km) without changing any sign or conclusion.
> Combining the AR(1) temporal design effect with a Moran's-I spatial
> design effect, a site panel's effective information is roughly an
> order of magnitude below its nominal block-date count (e.g. ≈
> 1,050–1,230 effective contrasts for S0's 14,680 block-dates)."

> **Suggested text — §3.2 (Fisher-z note).**
> "The Fisher-z sampling variance 1/(n − 3) is the Pearson approximation
> applied to Spearman coefficients from series of n = 9–10; it is
> mildly optimistic (≈ 6% in variance) and the per-block z values are
> discrete at this series length. Site summaries are dominated by the
> between-block variance τ² rather than by this approximation, and the
> median intervals are bootstrap-based. Blocks with |ρ_b| ≥ 0.999 are
> excluded before transformation (22 block-variables across all panels,
> ≤ 0.75% of any panel, all perfectly concordant); no block was excluded
> for a constant series."

> **Suggested text — §4.2 (LODO + meta-analysis robustness).**
> "Two post hoc robustness checks bound the pooled estimates. First,
> deleting any single acquisition date moves a site's E1 estimate by at
> most 0.10 (largest at the nine-date site S2) and never changes its
> sign. Second, re-pooling under REML and Paule–Mandel τ² estimators
> leaves every pooled estimate unchanged to three decimals; the
> DerSimonian–Laird τ² for RVI (0.84) is larger than the REML/
> Paule–Mandel value (0.49), and Hartung–Knapp intervals at k = 5 are
> wider than the normal intervals throughout (HH [0.51, 0.84]).
> Prediction intervals are wide — for HH, [−0.09, 0.95] — so the pooled
> means describe these five sites, not a guaranteed value at a new
> site; for RVI the prediction interval spans the attainable scale,
> formalising the site-dependence of its sign."

> **Suggested text — §4.3/§4.4 (continuous rice gradient).**
> "Modelling rice share continuously (post hoc; Fisher-z of the
> per-block RVI ρ on rice share with a quadratic term and site fixed
> effects, 2 km super-block bootstrap, 500 replicates) gives fitted ρ of
> −0.22 at rice share 0, −0.41 at 0.5 and −0.54 at 1.0. A
> within/between decomposition separates a within-site gradient
> (−0.40 z per unit rice share) from a steeper between-site gradient
> (−1.67); about 57% of the pooled three-stratum contrast reflects
> which sites contribute which strata rather than a within-site
> gradient. The gradient's direction is stable to leaving out any one
> site (fitted rice-0-to-rice-1 contrast 0.26–0.48) and to equal site
> weighting (fitted ρ at rice share 1: −0.61). These are associations
> along a historical (2023) rice-share gradient; they do not estimate
> an effect of rice."

> **Suggested text — §4.4/§5.4 (covariate ladder).**
> "A post hoc sequential ladder for D2 (SMAP, then weather, then rice
> share, then the HV × rice interaction) shows that SMAP adjustment
> alone attenuates the HH coefficient by 0.30 at S0 but by only
> 0.03–0.19 elsewhere, and that the weather step (antecedent
> precipitation and temperature) contributes most of the remaining
> attenuation; the pooled attenuation is 0.03 under the frozen
> covariate set but 0.44 once temperature is included, and at S2 the
> SMAP-only and fully adjusted coefficients move in opposite
> directions. The seasonal covariates are mutually collinear (site-date
> correlations with day of year up to |r| = 0.76) and rest on only
> 9–10 unique site-dates per site — for SMAP, on the 4–9 of those dates
> with a retrieval, realised as afternoon-overpass values at S0, S1
> and S4, morning values at S3 and a mixture at S2. Attenuation in D2
> therefore cannot be attributed to soil moisture specifically; it is
> sensitivity of the HH coefficient to seasonal conditioning, reported
> as association only. At S4 the unadjusted HH coefficient is ≈ 0 and
> its attenuation ratio is non-interpretable at any bootstrap
> replicate count."

---

## Reproducibility

Run: `.venv/bin/python src/09b_statistics.py` (single script; ≈ 70 min,
dominated by the time-boxed MixedLM bootstrap of §4.5; all other parts
complete in ≈ 5 min). Seeds: 20261130 (frozen-plan discipline) for
Moran/permutation, super-block and gradient bootstraps; 7 (frozen D2
seed) for the ladder bootstrap. No frozen file, plan, or manuscript
file was read-write accessed; all writes carry the `revB_` prefix.
