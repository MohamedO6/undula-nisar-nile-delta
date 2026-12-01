# Pipeline — run order, credentials, pilot results

Code in `src/`, numbered in run order. Shared definitions (sites S0–S4,
season, 50 m grid, 500 m blocks, RVI) live in `src/common.py`; raster
window reading in `src/gridio.py`. Design authority:
`docs/SITES_AND_DESIGN.md`; plan authority: `docs/ANALYSIS_PLAN_V2.md`
(Provisional GCOV, summer 2026, tracks 129A/028A/007D, winter dropped).

## Setup

```sh
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest tests/ -q     # 20 tests, all passing 2026-11-30
```

Sandbox/CI note: behind an egress proxy whose TLS chain GDAL rejects,
set `UNDULA_ALLOW_UNSAFESSL=1` for steps 02/03 (public data only; the
flag is opt-in in `gridio.py` and must never be used for step 04).

## Run order

| Step | Script | Credentials | Outputs |
|---|---|---|---|
| 01 | `src/01_catalogue.py` | **none** (public CMR + MPC STAC) | `data/derived/catalogues/<site>_<source>.json`, `summary.json` |
| 02 | `src/02_optical.py --site S0 [--source sentinel2\|landsat] [--max-dates N]` | none (MPC SAS signing) | `data/derived/per_block_optical_<site>.csv`, `common_mask_<site>_optical.npz` |
| 02b | `src/02b_crop_layers.py`; `src/02b_confounders.py [smap\|era5\|worldcover]` | Earthdata (SMAP only, via netrc); rest none | `crop_shares_rice2023.csv`, `phenology_calendar_cyran2025.csv`, `confounders_smap.csv`, `confounders_era5.csv`, `worldcover_shares.csv` |
| 03 | `src/03_sentinel1.py --site S0 [--max-dates N]` | none | `data/derived/per_block_sentinel1_<site>.csv` (on the step-02 common mask) |
| 04 | `src/04_nisar.py --site S0 [--track 129_A]` | **Earthdata Login — the only credentialed step** | `data/derived/per_block_nisar_<site>.csv` |
| 05 | `src/05_panel_analysis.py --sites S0 --sensor nisar\|s1` | none | `results/tables/panel_summary.json`, `per_block_rho_<site>_<sensor>.csv` |

Step 04 credential check without attempting any login:
`python src/04_nisar.py --check-only` → exit 0 if credentials are
available (env vars `EARTHDATA_USERNAME`/`EARTHDATA_PASSWORD` set, or a
`~/.netrc` entry for `urs.earthdata.nasa.gov`), exit 2 with instructions
otherwise. The script never prompts and never prints credential values.

## What ran successfully (2026-11-30)

- **Step 01 — full run, all 5 sites.** Per site (summer 2026):
  NISAR GCOV Provisional 19–26 granules / 19–26 dates (S0: 26 dates
  spanning all three tracks 007D + 028A + 129A, 2026-06-23 → 2026-10-21);
  Sentinel-1 RTC 29–77 dates; Sentinel-2 L2A 45–86 dates; Landsat C2 L2
  18–36 dates. Full counts in `data/derived/catalogues/summary.json`.
- **Step 02 — pilot, S0, Sentinel-2, 3 dates** (2026-06-01, 2026-08-15,
  2026-10-29; per-date tile mosaicking across T36RUV/T36RTV):
  valid cells 100% / 83.7% / 100%; **common mask 83.7% of the window**
  (an earlier non-mosaicked version gave 33.7% — mosaicking is required,
  and is now the code path). Regional median NDVI: 0.126 (Jun 1, early
  season) → 0.462 (Aug 15) → 0.182 (Oct 29). Output: 4,800 block-date
  rows (1,600 blocks × 3 dates).
- **Step 03 — pilot, S0, Sentinel-1, 3 dates** (2026-06-02, 2026-08-14,
  2026-10-31), on the step-02 common mask. Regional medians:
  VV −9.13/−9.32/−8.03 dB; VH −17.38/−15.47/−16.05 dB; C-band RVI
  0.52/0.80/0.54 — RVI peaking mid-season at C-band, the contrast the
  benchmark design ( §4.7.3) predicts against the L-band behaviour.
- **Steps 02–04 — full-season runs, S1–S4 (Workstream J,
  2026-11-30 → 2026-12-01).** All on the ≥80%-of-dates common-mask rule
  (O-2). Per site — optical dates processed / common-mask coverage /
  per-block rows; Sentinel-1 dates / rows; NISAR plan-track
  granule-dates (129_A + 028_A + 007_D only, per the frozen plan) / rows:
  - **S1:** 73 S2 dates / **mask 22.6% of window** / 116,800 rows;
    S1 29 dates / 46,400 rows; NISAR 26 (10+7+9) / 41,600 rows.
    The low S1 mask is the pre-registered rule applied to a cloudy
    window (many 20–30%-valid dates) — downstream block eligibility,
    not a processing error, decides the usable panel.
  - **S2:** 45 S2 dates / mask 82.9% / 72,000 rows; S1 29 / 46,400;
    NISAR 16 (028_A 7 + 007_D 9) / 25,600 rows. (The step-01 CMR
    catalogue lists 10 further granules on track 079 over the bbox;
    track 079 is outside the frozen plan tracks and was not processed.)
  - **S3:** 45 S2 dates / mask 98.5% / 72,000 rows; S1 77 / 123,200;
    NISAR 19 (129_A 10 + 007_D 9; no 028_A coverage) / 30,400 rows.
  - **S4:** 75 S2 dates / mask 100.0% / 120,000 rows; S1 51 / 81,600;
    NISAR 26 (10+7+9) / 41,600 rows.
  Operational notes: sandbox runtime restarts repeatedly killed
  processing sessions; the runs were completed by detached,
  self-healing drivers with per-step skip-if-done, step-03/04 retry
  loops, and a resumable step-03 runner (per-date append) that reuses
  this pipeline's own functions — outputs are schema-identical to
  `03_sentinel1.py`. Step 04's incremental append/resume-by-skip was
  exercised in anger (S1 finished on retry 2 with 18/26 granules
  banked). Full test suite at J's finish: **48 passed**.
- **Step 05 — pilot run on the Sentinel-1 panel** (3 matched date pairs):
  machinery verified end-to-end (date matching within ±4 days, E2
  regional Spearman, E4 first differences, MixedLM with block random
  intercepts on 4,704 block-dates). Pilot effect sizes are **not
  results**: with 3 dates, per-block ρ (needs ≥ 8 dates) and ESS are
  undefined by design and reported as such.
- **Tests — 20 passed** (`tests/`): Landsat NDVI scaling/QA (v1 rules),
  Sentinel-2 SCL masking, RVI arithmetic, catalogue parsing, date
  matching, block aggregation, and the **v1 regression test**
  reproducing HV–NDVI = 0.667, HH–NDVI = 0.762 and RVI–NDVI = −0.976
  from the v1 published files (fixtures in `tests/fixtures/`).

## Blocked on Earthdata (step 04 only)

Earthdata credentials were configured locally on 2026-11-30
(`~/.netrc`, mode 600, Mohamed's one-time authorisation for this
project's downloads only) and `earthaccess` netrc login is verified
authenticated. Transport note: `earthaccess.open` (fsspec/aiohttp)
fails through the sandbox egress proxy (SSL WRONG_VERSION_NUMBER);
step 04 therefore uses earthaccess for login/search only and a
`requests`-based ranged reader (4 MiB blocks, retries with length
verification) for HDF5 bytes. Step 04 appends each finished granule
to the per-block CSV and skips granules already present, so runs are
resumable after interruption.

## Open items (honest list)

- **O-1 (step 04) — CLOSED (2026-11-30, Workstream E):** verified
  against the first credentialed granule (129_A, 2026-06-23). GCOV is
  natively 10 m in the site UTM zone; its centre grid is offset
  (0.0, −10.0) m from the 50 m analysis grid, so step 04 now
  average-resamples HH/HV onto the exact analysis grid and asserts
  alignment (`assert_grid_aligned`, unit-tested). Reprojected HH
  median −8.61 dB reproduces v1's published value for that date.
- **O-2:** Step 02 implements the ≥80%-of-dates common-mask rule
  (done). S0's current mask is the interim Landsat one (24.5% of the
  window — several partial-path dates); the Sentinel-2 full-season
  backfill for S0 was restarted 2026-11-30 and steps 03/04/05 must be
  re-run on the S2 mask when it lands. Step 03 still selects the
  first S1 item per date — one primary S1 geometry per site remains
  to be frozen (audit C10).
- **O-3:** Confounder ingestion (design §4.5) slots in as step 02b
  before step 05's adjusted models; step 05 currently fits the
  unadjusted mixed model. **Part 1 done (2026-11-30):** crop-composition
  arm coded in `src/02b_crop_layers.py` — per-block rice shares for
  S0–S4 from the Africa Rice Map 2023 (Zenodo 10.5281/zenodo.13729353;
  `data/derived/crop_shares_rice2023.csv` + provenance `.md`), and the
  Cyran et al. 2025 Table 3 phenology calendar
  (`data/derived/phenology_calendar_cyran2025.csv`) for the D3 test.
  Loader contract: `load_crop_shares(site)` / `load_phenology_calendar()`.
  Note S4 is low-rice, not zero (mean share 0.089) — see provenance md.
  **WaPOR Egypt crop maps (audit rank 1) are BLOCKED:** the FAO dataset
  page exposes only an interactive data.apps.fao.org share view; no
  direct download/API route found and the WaPOR v3 API needs a personal
  token — see `data/raw/wapor/README.md` for the exact routes tried and
  what Mohamed must do. S0∩Sidi Ghazi overlap therefore remains
  unverified; `build_wapor_shares()` will compute it first once a
  raster is supplied. **Part 2 done (2026-11-30):** climate/land-cover
  arm coded in `src/02b_confounders.py` with the same loader contract
  (`load_smap` / `load_era5` / `load_era5_intervals` /
  `load_worldcover_shares`). SMAP SPL3SMP_E v006 soil moisture
  (earthaccess, netrc — the second credentialed step; granules are
  ~660 MB and are subset in place via authenticated HTTP Range
  requests because fsspec streaming bypasses the sandbox egress
  proxy; the base SPL3SMP is 36 km and has zero pixel centres inside
  the 20 km windows, so the enhanced 9 km product is used) as a
  site-date median of the 9 km pixels inside each window ->
  `confounders_smap.csv` (153 days x 5 sites, NaN rows explicit;
  AM coverage 37–50%, AM-preferred AM+PM series 59–61% daily and
  65–74% on NISAR dates — SMAP's 2-3 day revisit leaves genuine
  swath gaps). ERA5 daily precipitation + 2 m
  temperature -> `confounders_era5.csv`, via the Open-Meteo Archive
  API (CDS-free ERA5 route; MPC era5-pds was checked first and has no
  2026 items — monthly NetCDF only — and CHIRPS is not on MPC; the
  route used is recorded in the CSV header). ESA WorldCover 2021 v200
  per-block class shares -> `worldcover_shares.csv` (static mask per
  §4.5.3, not a crop map). O-3 is therefore closed except for the
  WaPOR item above, which remains blocked on FAO access.
- **O-4:** `results/` figures are not yet generated; step 05 tables are
  the only outputs.
- **O-5 (Workstream E, 2026-11-30): S0 NISAR processing + audit panel.**
  Track 129_A (primary, 10/10 dates) is fully processed for S0;
  tracks 028_A (7 dates) and 007_D (9 dates) are running as geometry
  sensitivity. `src/05b_panel_audit.py` implements the reviewer-audit
  requirements on top of step 05: primary-track-only confirmatory
  panel, eligible crop panel with logged analysis-set flow (S0:
  1,600 gross → 1,468 cropland ≥50% → 269 primary blocks on the
  interim Landsat mask), double-anomaly E1, E3 by stage, adjusted
  mixed model with SMAP/ERA5 confounders, D1–D6 with the §5.5
  decision table, per-date HH/HV dB table
  (`results/tables/regional_db_S0_129_A.csv`), and a paired
  NISAR–Sentinel-1 benchmark on identical block-dates (pending the
  full-season step-03 S0 run, in progress). S0 headline (crop panel,
  10 dates): E1 median ρ_b HV 0.55, HH 0.79, RVI −0.80; double-anomaly
  E1 HV 0.50, HH 0.74, RVI −0.58; NDVI lag-1 autocorr 0.66 → T_eff
  ≈ 2.1/block. Pooled cross-site inference awaits NISAR panels for
  S1–S4. Design-doc erratum (audit C4): the window holds 1,600 blocks
  at 500 m, not 400 — `SITES_AND_DESIGN.md` §§3.1/4.x denominators
  still need correcting by its owner.

## Workstream P run record (2026-12-01) — plan freeze + confirmatory pooled analysis

- **Analysis Plan v2.0 FROZEN** (commit `2720eb9`, 2026-12-01 00:54 UTC)
  before any S1–S4 outcome was computed: Provisional GCOV only, single
  summer-2026 season, five sites (S5 unused; S1 retained despite its
  22.6% common mask), primary NISAR track per site (S0/S1/S3/S4 129_A,
  S2 007_D — most dates, ties toward ascending) and primary Sentinel-1
  geometry per site (relative orbit 58 ascending at S0/S1/S2/S4, 131
  ascending at S3 — most processed dates in the step-03 series;
  per-date orbit from the step-01 catalogue's `sat:relative_orbit`,
  replicating step 03's first-item-per-date rule; processed date sets
  verified identical to catalogue date sets at all sites). Internal
  frozen plan, **not** an external pre-registration.
- **Step 05b per-site audits, S1–S4** (commit `b2fcba7`;
  `panel_audit_<site>.json`, `d_tests_<site>.json/csv`,
  `regional_db_<site>_<track>.csv`). Eligible crop panels: S1 318
  blocks × 10 dates; S2 1,188 × 9; S3 1,488 × 10; S4 1,286 × 10.
  E1 random-effects ρ (HV / HH / RVI): S1 0.571 / 0.703 / −0.567;
  S2 0.521 / 0.457 / −0.232; S3 0.652 / 0.826 / −0.660;
  S4 0.773 / 0.675 / **+0.677** (RVI positive at the low-rice
  control). D2 HH attenuation: S1 0.670, S2 −1.485, S3 0.306,
  S4 unstable (near-zero unadjusted β_HH; CI [−39, 58]). Per-site
  decision table: Row 2 at S1 (as at S0); no row at S2/S3/S4.
  Paired benchmark (all-dates variant): S2 dz +0.232 [0.168, 0.299]
  (518 blocks); S3 +0.042 [0.0005, 0.079] (722); S4 −0.382
  [−0.425, −0.339] (649); **S1 not estimable** — only 2 of the 10
  NISAR-matched optical dates are also Sentinel-1-matched under the
  frozen pairing rule (its RTC series has 29 dates), below the
  ≥4-paired-dates-per-block requirement. S2 D5 includes the water
  control panel (8 blocks ≥50% water); no D5 failure at any site.
- **Step 05c pooled analysis** (new `src/05c_pooled_analysis.py`;
  commit `d108ad8`; `pooled_panel.json`, `pooled_e1_meta.csv`,
  `paired_benchmark_pooled.csv`, `d_tests_pooled.json/csv`).
  Pooled E1 (DerSimonian–Laird across sites, Fisher-z): HV ρ 0.631
  [0.523, 0.719], tau² 0.034; HH 0.713 [0.568, 0.815], tau² 0.080;
  RVI −0.336 [−0.819, 0.425], tau² 0.840 — RVI's sign is
  site-dependent, so the pooled RVI is a heterogeneity statement,
  not a single effect. (I² ≈ 99% throughout is an artefact of the
  very small within-site standard errors; tau² on the z scale is
  the interpretable heterogeneity measure.) Pooled double-anomaly:
  HV 0.466 [0.341, 0.576]; HH 0.534 [0.415, 0.636]; RVI −0.133
  [−0.450, 0.214]. Pooled paired benchmark, primary geometry:
  dz +0.067 [0.015, 0.122] over 1,406 blocks — estimable only at
  S2/S3, because at S0/S1/S4 the primary-orbit Sentinel-1 series
  shares <4 optical dates with the NISAR series under the frozen
  pairing rule (the ascending S1 pass is nearly anti-phased with
  the NISAR cadence in summer 2026). All-dates sensitivity:
  dz −0.031 [−0.054, −0.006] over 2,738 blocks (S0/S2/S3/S4).
  Pooled D1 (RE RVI by stratum): rice-dominant −0.658 (1,080 blocks),
  mixed −0.411 (1,422), low-rice −0.133 (3,229). Pooled D2 HH
  attenuation 0.028 [−0.014, 0.051] — the S0/S1 attenuation does
  **not** generalise. Pooled D3: HH excess in−out of flooding
  window −1.27 dB (no excess; bounded, left-censored). Pooled D6:
  HV peak soil share > 0.5 in all strata (0.60–0.74).
  **Pooled decision table: no row fully matched** (Row 2 fails only
  on the D2 ≥50% attenuation criterion) — this **differs from S0's
  Row-2 match**, and mechanism language must follow the pooled
  table: moisture mediation is site-dependent, not a Delta-wide
  constant. Machinery checks exact: 05c's in-memory per-site E1
  reproduces every per-site audit JSON with max abs diff 0.0, and
  the S0 all-dates benchmark reproduces the final S0 file to full
  precision (849 blocks, dz 0.013946, CI [−0.022, 0.051]).
- **Bug found and fixed during P** (commit `0dae4b0`): 05b's
  `fisher_summary` aligned per-block n by index label; on pooled
  panels (block ids repeat across sites) `.loc` silently expanded
  the array (05c D1 crash, shapes 20,378 vs 3,229). Alignment is
  now positional — numerically identical for single-site callers.
  Regression test in `tests/test_frozen_plan.py`; suite 52/52.
- **Step 06 ML benchmark, full data** (commit `639492f`;
  `ml_benchmark.json`): 139,662 common-support rows, all five sites
  LOSO-eligible. NDVI-anomaly LOSO — C−A (NISAR added value over
  Sentinel-1): ridge ΔRMSE +0.0011 / ΔR² −0.017 (none); HGB
  ΔRMSE −0.0041 / ΔR² +0.060 (modest, model-dependent; for HGB,
  C beats A on RMSE in 3 of 5 held-out sites — S0, S3, S4 — and
  loses narrowly at S1, S2; per-fold values in the JSON). D−C
  (confounders): ΔR² +0.167
  (ridge) / +0.150 (HGB) — the moisture/weather/crop covariates
  carry the largest added predictive signal. NISAR-only (B) is
  worse than Sentinel-1-only (A) out-of-site. First differences
  (d_ndvi) LOSO: all R² ≈ 0–0.08 and deltas negligible — an honest
  near-null. No re-tuning was performed.
- **Step 07 maturity check** (new `src/07_maturity_check.py`;
  commit `b2fcba7`; `maturity_check_S0.json`): live CMR search of
  Validated GCOV over S0 (Oct–Nov 2026) found 10 granules (007_D
  2026-10-24; 028_A 2026-10-26; 129_A 2026-11-02/-14/-26; …).
  **No Validated 129_A granule exists on 2026-10-21**, and no
  Validated granule shares track+date with any processed
  Provisional granule — no like-for-like maturity comparison is
  possible for summer 2026; the limitation sentence is recorded in
  the JSON for the manuscript.
- **Open items after P:** O-2 is now closed for geometry (frozen
  plan items 3–4); the paired-benchmark estimability limits at
  S0/S1/S4 (primary geometry) and S1 (all dates) are documented
  properties of the frozen pairing rule, not processing gaps.
  O-4 (figures) remains open. Step 05's base `panel_summary.json`
  remains the S0-only base-layer output; the audit layer (05b/05c)
  is the confirmatory record.
