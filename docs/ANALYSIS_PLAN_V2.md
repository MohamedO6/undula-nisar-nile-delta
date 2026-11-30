# Analysis Plan v2 — Confirmatory Expansion (DRAFT, to be frozen before expanded results are read)

Frozen-plan discipline follows v1 (Undula `pipeline/season_check_plan.json`):
selection rules depend on quality/coverage only, never on outcome values.

## Research questions

1. Does NISAR L-band HH/HV gamma0 seasonal change agree with optical greenness
   (Landsat 8/9 + Sentinel-2 NDVI) across multiple Nile Delta sites, multiple
   orbit tracks (129 A, 028 A, 007 D), and the summer 2026 growing season?
   (Amended 2026-11-30, decision by Mohamed: proceed on Provisional now.
   The winter 2025/26 arm was dropped — no science-grade GCOV exists for
   Feb–May 2026; see docs/DATA_ACCESS.md. A winter-season replication on
   Validated products is future work, not part of this paper.)
2. What does NISAR add over Sentinel-1 C-band over the same fields and dates
   (added-value benchmark, same pipeline)?
3. How much of the backscatter seasonality is explained by confounders —
   soil moisture, irrigation/flooding, crop composition — and can the
   negative RVI–NDVI association (−0.976 in v1) be explained by scattering
   physics (surface / double-bounce vs volume)?

## Design decisions (fixed in advance)

- **Products:** NISAR GCOV *Provisional* V1 (CRID P05023) for summer 2026 —
  Validated (P05036) covers acquisitions from 2026-10-21 onward only and the
  validated reprocessing of earlier data is planned for 2027
  (docs/DATA_ACCESS.md). Product maturity is stated openly in the manuscript
  as an early-mission evaluation. Sensitivity check: for the late-October
  acquisitions available in both maturities, compare Provisional vs Validated
  summaries and report the maturity effect. Granule IDs and CRID recorded
  per scene.
- **Common support:** radar and optical summaries recomputed on the *identical*
  valid-pixel mask per site-date; no whole-window vs subset comparison.
- **Units of analysis:** field/block panel (spatial blocks and, where boundaries
  are available, fields), not one regional median per date. Mixed-effects /
  panel correlation with block bootstrap and temporal-autocorrelation-aware
  inference; effective sample size reported.
- **Sites:** Kafr El Sheikh (v1 site) + at least 3 additional Delta sites with
  contrasting crop mixes (to be listed here with coordinates before download).
- **Benchmark:** Sentinel-1 RTC gamma0 VV/VH processed through the same
  aggregation and statistics; Sentinel-2 NDVI as optical sensitivity check.
- **Confounders:** SMAP / NISAR soil-moisture product, ERA5 precipitation,
  ESA WorldCover + available crop statistics for composition; crop calendars
  for rice/cotton/maize (summer) and wheat/berseem (winter) in the Delta.
- **RVI analysis:** HH, HV, HH−HV (dB), HH/HV ratio and RVI reported for every
  site-season; dual-pol decomposition reasoning pre-specified, not post-hoc.
- **Exclusions:** documented per scene with reasons, as in v1.
- **Reporting:** effect sizes with intervals; p-values only with
  autocorrelation correction; no lag search to maximise correlation.

## Open items before freezing

- [ ] Final site list and coordinates
- [ ] Validated GCOV availability confirmed for all site-seasons
- [ ] Crop-boundary source chosen
- [ ] Target journal shortlist agreed with authors
