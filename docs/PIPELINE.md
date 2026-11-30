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

No Earthdata credentials exist in this environment
(`04_nisar.py --check-only` → "NOT available", exit 2, verified
2026-11-30). Everything else is unblocked. To unblock: Mohamed creates
a free Earthdata Login and stores it locally (netrc or env vars) on the
pipeline machine — see `docs/DATA_ACCESS.md` §5. No other step, and no
part of the analysis design, waits on anything else.

## Open items (honest list)

- **O-1 (step 04, pre-run check):** GCOV native-grid cropping in
  `04_nisar.py` follows v1; before the first credentialed run, verify
  the cropped 50 m block-mean grid aligns cell-for-cell with the common
  mask (grid origin/snap), and add an assertion on shape == (400, 400).
  The current code masks defensively but the alignment assertion must
  be confirmed against a real granule.
- **O-2:** Step 02 full runs should implement the ≥80%-of-dates common
  mask rule (design §3.1) instead of the pilot's all-dates intersection,
  and step 03 should fix one primary S1 geometry per site in the frozen
  plan (currently first item per date).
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
  raster is supplied. **Still open:** SMAP/ERA5 site-date covariates
  and the WorldCover static mask (step 02b part 2).
- **O-4:** `results/` figures are not yet generated; step 05 tables are
  the only outputs.
