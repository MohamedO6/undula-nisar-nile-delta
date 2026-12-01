# Analysis Plan v2 — Confirmatory Expansion — **FROZEN v2.0**

**Freeze timestamp:** 2026-12-01 00:54 UTC.
**Frozen by:** Workstream P, before any S1–S4 outcome was computed.
**State of knowledge at freeze:** v1 (single-site, 8 matched dates) and the
S0 v2 panel (final, Sentinel-2 common mask) were already computed and are
inputs to this plan's hypotheses, as recorded in the amendment log. No
S1–S4 panel statistic, D-test, benchmark difference or ML metric had been
computed or inspected at freeze time (`results/tables/` contained only
S0 files and the earlier insufficient-data ML diagnostic).
**Status after this freeze:** this document governs the confirmatory
analysis. Any later change requires a dated amendment appended to the
log at the end; the frozen text itself is not edited.
**Registration status:** this is an internal frozen plan with
frozen-plan discipline (selection rules depend on quality/coverage
only, never on outcome values). It is **not** an external
pre-registration and must not be described as "pre-registered" in the
manuscript (reviewer audit C1).

## Research questions

1. Does NISAR L-band HH/HV gamma0 seasonal change agree with optical
   greenness (Landsat 8/9 + Sentinel-2 NDVI) across multiple Nile Delta
   sites and the summer 2026 growing season?
2. What does NISAR add over Sentinel-1 C-band over the same fields and
   dates (added-value benchmark, same pipeline)?
3. How much of the backscatter seasonality is explained by confounders —
   soil moisture, irrigation/flooding, crop composition — and can the
   negative RVI–NDVI association (−0.976 in v1) be explained by
   scattering physics (surface / double-bounce vs volume)?

## Resolved design decisions (frozen)

1. **Product and season.** NISAR GCOV *Provisional* V1 (CRID P05023)
   only, **single season: summer 2026** (June–October). The winter
   2025/26 arm is dropped: no science-grade GCOV exists for Feb–May
   2026 and Validated GCOV (`NISAR_L2_GCOV_V1`, CRID P05036) covers
   acquisitions from 2026-10-21 onward only (docs/DATA_ACCESS.md).
   Product maturity is stated openly in the manuscript as an
   early-mission evaluation. Validated data enter **only** through the
   maturity sensitivity check in item 11.
2. **Sites (final list).** Five 20 × 20 km windows, centres:
   S0 Kafr El Sheikh (31.10 N, 30.95 E); S1 Mansoura–Belqas, Dakahlia
   (31.08 N, 31.42 E); S2 Kafr Saad–Faraskur, Damietta (31.28 N,
   31.70 E); S3 Damanhur–Nubaria fringe, Beheira (30.95 N, 30.42 E);
   S4 Shibin El Kom–Quesna, Menoufia (30.62 N, 30.95 E). All five
   passed the pre-freeze catalogue/coverage checks and were processed;
   the reserve site S5 is **not** used. S1's Sentinel-2 common mask
   covers only 22.6% of its window (the pre-registered ≥80%-of-dates
   rule applied to a cloudy window); S1 is retained as processed, its
   smaller eligible panel is reported as-is, and the mask limitation
   is stated in the manuscript. No site substitution after processing.
3. **Primary NISAR track per site** — one geometry per site for all
   confirmatory estimands; other tracks are sensitivity only and are
   never pooled into headline estimands or first differences.
   Selection rule (coverage only): the plan track (129_A / 028_A /
   007_D) with the most processed dates; ties broken toward an
   ascending track. Resulting freeze:

   | Site | Primary track | Dates | Other tracks (sensitivity) |
   |---|---|---|---|
   | S0 | 129_A | 10 | 028_A (7), 007_D (9) |
   | S1 | 129_A | 10 | 028_A (7), 007_D (9) |
   | S2 | 007_D | 9 | 028_A (7) |
   | S3 | 129_A | 10 | 007_D (9) |
   | S4 | 129_A | 10 | 028_A (7), 007_D (9) |

   (S0's 129_A was already frozen by Workstream E on the same rule.)
4. **Primary Sentinel-1 geometry per site.** Step 03 processed one
   RTC item per date (first item by sensing time — a fixed,
   outcome-blind rule), so each site's processed series mixes pass
   directions across dates. The benchmark's confirmatory form is
   therefore restricted to **one primary geometry per site**: the
   relative orbit contributing the most processed dates (per-date
   item identity recovered from the step-01 catalogue, which
   replicates step 03's selection rule exactly — processed date sets
   verified identical to catalogue date sets at all five sites);
   ties broken toward ascending, then toward the lower orbit number.

   | Site | Primary S1 geometry | Dates in processed series |
   |---|---|---|
   | S0 | relative orbit 58, ascending | 25 |
   | S1 | relative orbit 58, ascending | 26 |
   | S2 | relative orbit 58, ascending | 26 |
   | S3 | relative orbit 131, ascending | 26 |
   | S4 | relative orbit 58, ascending | 25 |

   The paired benchmark (item 9) is computed on primary-geometry
   dates. The as-processed all-dates series is a labelled sensitivity,
   reported alongside. S0's already-final benchmark file used the
   all-dates series; it stands unmodified as that variant, and the
   primary-geometry benchmark is computed uniformly for all five
   sites in the Workstream P outputs.
5. **Units and eligibility.** 500 m blocks (1,600 per window) are the
   units; no field-boundary layer was available, so the field-level
   sensitivity in the design document is dropped and blocks are the
   only units. Eligible crop panel (design §3.1, as implemented in
   `src/05b_panel_audit.py`): ≥50% WorldCover cropland, ≥80% of
   in-mask pixels valid on ≥80% of matched dates, ≥50% of the block
   inside the common mask; block-dates with valid fraction < 0.5 are
   excluded. Per-block Spearman ρ requires **≥4 matched dates** (the
   audit-layer threshold fixed by Workstream E before S0's final run
   and applied uniformly; this supersedes the ≥8 figure in design
   §4.1, which governed only the base step-05 estimator). The full
   analysis-set flow is logged per site.
6. **Common support and matching.** Radar and optical summaries are
   computed on the identical per-site common valid-pixel mask
   (Sentinel-2-based, ≥80%-of-dates rule). Date matching follows the
   v1 rule: nearest unused optical date within ±4 days, selection by
   date/quality only. No lag search.
7. **Confounders (as executed, step 02b).** SMAP SPL3SMP_E v006
   (9 km) soil moisture as a site-date covariate; ERA5 daily
   precipitation and 2 m temperature (Open-Meteo Archive route,
   recorded in the CSV header), precipitation aggregated over the
   12 days preceding each acquisition; ESA WorldCover 2021 v200
   per-block class shares (static mask, not a crop map); block rice
   shares from the Africa Rice Map 2023. Crop strata for D1/D3/D6:
   rice-dominant (rice share ≥ 0.5), low-rice (< 0.2), mixed
   (between), from the same rice layer at every site.
8. **Estimands and estimators** (design §§3.3, 4.1–4.4, implemented
   in steps 05/05b): E1 within-block temporal Spearman (primary;
   median ρ_b, DerSimonian–Laird random-effects Fisher-z summary,
   2 km super-block bootstrap CI on the median, 2,000 replicates),
   double-anomaly E1 (block and site-date effects removed), E2
   regional (descriptive), E3 spatial by season stage, E4 first
   differences (within primary track only), ESS from lag-1
   autocorrelation. D2 attenuation from the adjusted MixedLM pair
   (unadjusted: NDVI ~ HV + HH; adjusted: + SM + antecedent precip +
   rice share + HV×rice), with super-block bootstrap CI on the HH
   attenuation; attenuation is a consistency test at site-date
   resolution, **not** a mediation claim.
9. **Paired Sentinel-1 benchmark.** NISAR HV vs Sentinel-1 VH per-block
   Spearman on **identical block-dates** (same block, same matched
   optical date, eligible crop panel), summarised as the mean paired
   Fisher-z difference with a 2 km super-block bootstrap 95% CI
   (positive = NISAR stronger). "No added value" is a pre-accepted,
   reportable outcome.
10. **D1–D6 and the decision table.** Tests D1–D6 exactly as specified
    in SITES_AND_DESIGN.md §5.4, and the §5.5 decision table applied
    **as written**, per site and pooled. Mechanism language in the
    manuscript must match the pooled table's matched row; if no row
    matches, conclusions are bounded accordingly. Dual-pol
    quantities only: no Freeman–Durden or Cloude–Pottier claims.
11. **Maturity sensitivity check.** Search Validated GCOV
    (`NISAR_L2_GCOV_V1`) for S0 track 129_A on 2026-10-21 (the final
    Provisional acquisition). If a Validated granule exists, process
    it through the identical grid/mask/block machinery and report
    per-block HH/HV differences against the Provisional values. If
    none exists, enumerate the Validated granules that do exist over
    S0 in late October 2026; if any Validated granule shares track
    and date with a processed Provisional granule, run the same
    comparison on that pair; otherwise record that no
    like-for-like maturity comparison is possible for summer 2026
    and carry the corresponding limitation sentence into the results.
12. **ML benchmark.** Exactly as pre-specified in docs/ML_MODULE.md
    and `src/06_ml_benchmark.py` (frozen before any ML result):
    ablations A (S1 only), B (NISAR only), C (S1+NISAR), D (C +
    confounders); Leave-One-Site-Out CV primary, spatially blocked
    folds secondary; ΔRMSE/ΔR² for C vs A and D vs C on identical
    folds. A null result is reportable. No re-tuning after seeing
    results.
13. **Pooled five-site analysis** (specified here, before S1–S4
    outcomes exist):
    - *Pooled E1 / double-anomaly:* DerSimonian–Laird random-effects
      meta-analysis across the five sites of the per-site Fisher-z
      random-effects estimates, per variable (HV, HH, RVI). Report
      pooled ρ, 95% CI, tau², I² and Cochran's Q. Sensitivity: one
      block-level random-effects summary over all blocks pooled.
    - *Pooled paired benchmark:* per-block paired Fisher-z
      differences (primary S1 geometry) combined across sites;
      pooled mean with a site-stratified 2 km super-block bootstrap
      CI (2,000 replicates, seed 20261130). Per-site differences and
      the all-dates-series sensitivity reported alongside. Machinery
      check: the all-dates recomputation for S0 must reproduce the
      final S0 file (+0.014 [−0.022, +0.051], 849 blocks).
    - *Pooled D-tests:* D1 and D6 on the concatenated primary crop
      panels by rice stratum; D2 from the same MixedLM pair fitted
      on the concatenated panels with site fixed effects and
      site-qualified block groups; D3 on the concatenated
      rice-dominant blocks (same flooding window, ≤ 2026-07-15,
      bounded-consistency interpretation); D5 evaluated per site —
      the pooled D5 fails if any site's control panel fails, with
      the failing sites named; D4 from the pooled paired benchmark
      and D1 trajectories. The §5.5 decision table is then applied
      to the pooled D-values exactly as written, and agreement or
      disagreement with S0's matched row (Row 2) is stated.
14. **Seeds and software discipline.** Bootstrap/ML seed 20261130
    throughout (05b internal seeds as coded). Full test suite must
    stay green; new code ships with tests.
15. **Journal choice** is an authors' decision and does not govern
    the analysis; it is removed from this plan's open items
    (shortlist in docs/LITERATURE.md).

## Open items from the draft — resolution

- Final site list and coordinates → resolved (item 2).
- Validated GCOV availability → resolved (item 1: Provisional for the
  season; Validated only via item 11).
- Crop-boundary source → resolved (item 5: none available; blocks
  only, rice shares from Africa Rice Map 2023).
- Target journal shortlist → removed from the plan (item 15).

## Amendment log

- **2026-11-30 (draft stage):** winter arm dropped and Provisional
  adopted for summer 2026 by Mohamed's decision ("proceed on
  Provisional now"); recorded in the draft plan and DATA_ACCESS.md.
- **2026-11-30 (Workstream E):** audit-layer fixes implemented in
  step 05b before S0's final run — one primary track per site
  (S0: 129_A), eligible crop panel with logged flow, double-anomaly
  E1, paired benchmark on identical block-dates, ≥4-date threshold
  for per-block ρ.
- **2026-12-01 00:54 UTC (Workstream P):** plan frozen as v2.0 (this
  document) before any S1–S4 outcome was computed. Primary NISAR
  tracks for S1–S4 and primary Sentinel-1 geometries for all sites
  fixed by the coverage rules in items 3–4; pooled analysis
  specified in item 13; S1 retained despite its 22.6% common mask
  (item 2).
