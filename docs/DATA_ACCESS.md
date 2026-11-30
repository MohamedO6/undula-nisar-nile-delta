# Data Access Audit — Workstream A

Audit date: **2026-11-30**. Method: public catalogue queries only (NASA CMR
granule search and Microsoft Planetary Computer STAC), plus ASF/NISAR
documentation. No login was attempted and no products were downloaded.
Study window used for all catalogue counts: bbox lon 30.70–31.20, lat
30.90–31.30 (intersects the 20 × 20 km v1 window at 31.10 N, 30.95 E,
Kafr El Sheikh). Counts are granules intersecting that box, so they are an
upper bound on granules fully covering any single 20 × 20 km site window.

## Headline findings (read this first)

1. **Validated GCOV exists but does NOT cover either planned season.**
   `NISAR_L2_GCOV_V1` (Validated, CRID P05036) was released 2026-11-06 and
   covers acquisitions **from 2026-10-21 onward only**. A validated
   reprocessing campaign for everything acquired before 2026-10-21 is
   planned for **2027**, with products published progressively as generated
   (ASF, *Available NISAR Data*, "2027: Validated reprocessing").
2. **Summer Jun–Oct 2026 is covered — by Provisional, not Validated.**
   29 Provisional granules / 27 distinct dates over the window
   (ascending tracks 129 & 028, descending track 007), including all 10 v1
   dates. This is the same maturity v1 already used.
3. **Winter Nov 2025–Apr 2026 is effectively NOT available as a NISAR
   season.** The only GCOV in that window is **Beta (pre-calibration)**:
   8 granules, 5 dates, 2025-11-12 → 2026-01-11, ascending track 028 only.
   There is **no GCOV of any maturity from Feb–May 2026** over the Delta
   (CMR hits = 0 in all three collections), and Beta products are
   explicitly "not intended for use in scientific research" (CMR
   collection summary). The v2 plan's winter 2025/26 arm cannot be run
   as designed.
4. **Catalogue search is NOT blocked by credentials.** CMR granule search
   and ASF Vertex metadata search are fully public (all counts below were
   obtained unauthenticated). The **only** credential block is
   downloading/streaming product bytes, which requires a free NASA
   Earthdata Login (EDL) via `earthaccess` / ASF.
5. **Optical + Sentinel-1 coverage is excellent for both seasons**
   (Planetary Computer, public STAC): Sentinel-1 RTC 77 (winter) / 51
   (summer) distinct dates; Sentinel-2 L2A 86 / 76; Landsat C2 L2 43 / 36.
   The benchmark and optical arms have no access problem.
6. **NISAR soil moisture (SME2) is Provisional only** — no Validated SME2
   collection exists or is expected before 2027. SME2 Provisional mirrors
   GCOV availability (29 granules summer 2026; 0 in winter window; Beta
   SME2 has 9 granules Nov 2025–Jan 2026).

## 1. NISAR GCOV maturity levels and identification

| Maturity | CMR short name | CRID in granule ID | Acquisitions covered | Status at 2026-11-30 |
|---|---|---|---|---|
| Beta (pre-calibration) | `NISAR_L2_GCOV_BETA_V1` | `X05009` / `X05010` (examples) | Subset of 2025-10-17 → 2026-01-20, ≤8 acquisitions/track | Released Feb 2026; not fully calibrated; not for science use |
| Provisional | `NISAR_L2_GCOV_PROVISIONAL_V1` | `P05023` | All acquisitions 2026-06-17 → partway through 2026-10-23 | Released 2026-07-20; calibrated, partially validated |
| **Validated** | **`NISAR_L2_GCOV_V1`** | **`P05036` or higher** | **All acquisitions from 2026-10-21 onward** | **Released 2026-11-06; fully calibrated & validated (L0–L2)** |

Identification rules (verified against live CMR granule titles):

- Maturity is carried by the **collection short name** (Validated
  collections omit the maturity word) and by the **CRID token** inside the
  granule ID — *not* by the infix: granule titles in all three collections
  start `NISAR_L2_PR_GCOV_…`. Example Validated granule over the Delta:
  `NISAR_L2_PR_GCOV_034_007_D_073_4005_DHDH_A_20261024T164220_…_P05036_N_F_J_001`
  (cycle 034, track 007, descending, frame 073). The same acquisition in
  Provisional carries `_P05023_`; Beta carries `_X05009_`/`_X05010_`.
- DOIs follow the same pattern (Provisional 10.5067/NIL2GCOV-P1, Beta
  -B1, Validated -V1).
- ASF warns against mixing maturities/CRIDs in one time series:
  differences can be processing artefacts, not geophysics.
- Validated known issue relevant here: ~30% of data in specific radar
  modes acquired **before 2026-11-12** carries ~1 dB radiometric
  residuals / polarimetric phase inconsistency; fixed for acquisitions
  after 2026-11-12, earlier data to be corrected in the 2027
  reprocessing. So even the Oct 21–Nov 12 2026 Validated granules need
  the known-issues check per mode.

## 2. GCOV catalogue availability over Kafr El Sheikh (CMR, unauthenticated)

### By collection × season window

| Collection | Winter 2025-11-01 → 2026-04-30 | Summer 2026-06-01 → 2026-10-31 | Validated era 2026-10-21 → 2026-11-30 |
|---|---|---|---|
| Validated `NISAR_L2_GCOV_V1` | **0** | 3 granules / 2 dates (2026-10-24, -26 only) | 13 granules / 9 dates |
| Provisional `…_PROVISIONAL_V1` | **0** | **29 granules / 27 dates** (2026-06-23 → 2026-10-21) | 1 granule (2026-10-21, the v1 track-129 date) |
| Beta `…_BETA_V1` | 8 granules / 5 dates (2025-11-12 → 2026-01-11) | 0 | 0 |
| Any GCOV, Feb–May 2026 gap check | **0 in all collections** | — | — |

### By track (granules / distinct dates)

| Window | Track 129 A, frame 017 | Track 028 A, frames 017+018 | Track 007 D, frame 073 |
|---|---|---|---|
| Summer 2026 (Provisional) | 10 / 10 (the v1 stack, 12-day cadence) | 7+3 / ~8 | 9 / 9 |
| Winter 2025/26 (Beta only) | — | 5+3 / 5 | — (no descending Beta over window) |
| 2026-10-21 → 11-30 (Validated) | 3 / 3 | 4+3 / ~4 | 3 / 3 |

Notes:

- Summer 2026 ascending coverage is denser than v1 used: tracks 129 and
  028 both image the window, plus descending track 007 — the v2
  multi-geometry design is feasible for summer on Provisional data today.
- The Beta winter dates (Nov 12, Nov 24, Dec 6, Dec 18, Jan 11) are a
  12-day ascending series but stop in mid-January; there is no NISAR
  product of any kind for the Feb–Apr 2026 wheat/berseem peak and harvest.

### Blocker analysis

- **Catalogue/metadata search: no blocker.** CMR
  (`cmr.earthdata.nasa.gov/search/granules.json`) and ASF Vertex search
  work without credentials; every count above is from unauthenticated
  CMR queries run 2026-11-30.
- **Download/stream: blocked without EDL.** `earthaccess` search works
  anonymously, but `earthaccess.download` / `earthaccess.open` (HTTPS or
  S3) require an Earthdata Login (ASF NISAR earthaccess guide: "Downloading
  (or streaming) NISAR data requires logging in with your Earthdata
  Login"). This is the single step Mohamed must unblock (see §5).

## 3. Sentinel-1 / Sentinel-2 / Landsat via Microsoft Planetary Computer

Public STAC search (`planetarycomputer.microsoft.com/api/stac/v1`),
same bbox, unauthenticated. Asset *download* uses MPC's free SAS signing;
no Earthdata account involved.

| Collection | Winter 2025/26 items / dates | Summer 2026 items / dates | Resolution / notes |
|---|---|---|---|
| `sentinel-1-rtc` | 117 / 77 | 84 / 51 | ~30 m RTC gamma0 VV/VH, ASF-processed; ~6-day effective cadence over window |
| `sentinel-2-l2a` | 198 / 86 | 181 / 76 | 10–20 m; NDVI at 10 m; cloud filtering still required |
| `landsat-c2-l2` | 86 / 43 | 71 / 36 | 30 m, paths 177/178 × rows 038/039 (two-path overlap doubles cadence) |

Conclusion: the Sentinel-1 benchmark and both optical series are fully
available for **both** seasons — including the winter season that NISAR
cannot cover. A winter arm built on Sentinel-1 + Sentinel-2/Landsat alone
is possible, but it would not be a NISAR winter result.

## 4. Confounder datasets

| Dataset | Access route | Resolution / cadence | Status & caveats for this paper |
|---|---|---|---|
| **NISAR SME2 soil moisture** (`NISAR_L3_SME2_PROVISIONAL_V1`; Beta: `NISAR_L3_SME2_BETA_V1`) | ASF/CMR + earthaccess; **EDL required to download** | 200 m EASE-Grid 2.0 (400 m posting for 5+5 MHz), per-acquisition, ~72 h latency | **Provisional only; no Validated SME2 before 2027.** CMR over window: 29 granules summer 2026, 0 in winter window, 9 Beta granules Nov 2025–Jan 2026. Accuracy goal 0.06 m³/m³; retrievals flagged over dense vegetation (VWC > 5 kg/m²), urban, water — Delta cropland will carry flags. CRID matters: P05036-generated SME2 still lands in the Provisional collection. |
| **SMAP soil moisture** (`SPL3SMP_E` enhanced; `SPL3SMP` base; `SPL4SMAU` root-zone) | NSIDC DAAC via earthaccess/CMR; **EDL required to download**; also in Google Earth Engine (`SPL3SMP_E.005`, `SPL4SMGP.007`) without Earthdata | 9 km (enhanced) / 36 km native; daily composites, top ~5 cm (L4: modelled root zone) | Mature, validated, continuous over both seasons. **Scale caveat:** one 9 km SMAP cell ≈ half the 20 km site window — usable only as a *regional* moisture covariate (1–4 cells per site), never as field-level truth. |
| **ERA5 / ERA5-Land** | Copernicus CDS API (free CDS account + API key, separate from EDL); ERA5 also on Planetary Computer as `era5-pds`; ERA5-Land in GEE | ERA5 0.25° (~28 km) hourly; ERA5-Land 0.1° (~11 km) hourly | Precipitation + temperature for both seasons, no gaps. CDS download is the slow/queued route; MPC/GEE mirrors are faster for a small bbox. Same regional-covariate scale caveat as SMAP. |
| **ESA WorldCover** | Planetary Computer collection `esa-worldcover` (verified: tile `ESA_WorldCover_10m_2021_v200_N30E030` covers the window; 2020 v100 also present); also Terrascope | 10 m, static maps for 2020 & 2021 | Free, no login for MPC asset access beyond SAS signing. Caveat: 2020/21 land cover vs 2026 imagery — good for masking urban/water/built-up and broad cropland extent, **not** a 2026 crop-type map. Crop composition still needs another source (crop statistics / Sentinel-2 classification). |

## 5. What Mohamed must do to unblock

1. **Create / confirm a free NASA Earthdata Login** and, on the machine
   that will run the pipeline, store it for earthaccess (netrc or
   interactive login) — *do not share the password in chat*. This single
   step unblocks: NISAR GCOV/SME2 download & streaming, SMAP download.
   Everything else (catalogues, MPC, WorldCover) already works.
2. **Decide the maturity question — this is now a design decision, not a
   technicality.** Options:
   - **(a) Proceed on Provisional (P05023) for summer 2026** and state it
     plainly, with a commitment to re-run the headline analysis on
     Validated data when the 2027 reprocessing lands (analysis-plan
     amendment needed: v2 currently says "Validated only", which is
     impossible for Jun–Oct 2026 today).
   - **(b) Wait for the 2027 validated reprocessing** of pre-Oct-21-2026
     data before freezing results — safest scientifically, costs months
     and the schedule is ASF's, not ours.
   - **(c) Reframe the seasons:** summer arm on Provisional 2026 now;
     winter arm becomes **winter 2026/27 on Validated data** (available
     from 2026-10-21, 9 dates already by Nov 30) — but that season is
     incomplete until ~Apr 2027.
   - The **winter 2025/26 NISAR arm should be dropped** in all options:
     Beta-only, 5 ascending dates, no Feb–Apr coverage, pre-calibration.
3. **Optionally register for a free Copernicus CDS account/API key** if
   ERA5 is pulled from CDS rather than the Planetary Computer mirror
   (mirror preferred — no extra account).
4. Nothing else needs the authors: Sentinel-1/2, Landsat, WorldCover,
   SMAP-via-GEE and all catalogue work are already unblocked.

## Sources (accessed 2026-11-30)

- ASF NISAR Data User Guide, *Available NISAR Data* —
  https://nisar-docs.asf.alaska.edu/availability-overview/
- ASF NISAR Data User Guide, *Validated Products release notes (CRID
  P05036)* and *Soil Moisture (SME2)* pages — nisar-docs.asf.alaska.edu
- ASF NISAR Data User Guide, *Finding NISAR Data with Earthaccess*
  (short-name tables; EDL requirement) — nisar-docs.asf.alaska.edu/earthaccess/
- NASA CMR collection & granule search (unauthenticated queries run for
  this audit) — cmr.earthdata.nasa.gov
- Microsoft Planetary Computer STAC API (unauthenticated search) —
  planetarycomputer.microsoft.com/api/stac/v1
- NASA Earthdata, *Global NISAR Soil Moisture Product* (SNWG) —
  earthdata.nasa.gov
