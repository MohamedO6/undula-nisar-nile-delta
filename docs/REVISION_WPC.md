# Work Package C — Crop layers, site contrasts, benchmark and mask sensitivities

**Status: POST HOC / exploratory throughout.** Produced 2026-12-01 for the Q1
revision (Revision Instructions §§4, 8, 11, 14). Nothing here alters any frozen
result; all outputs are NEW files (`src/09c_revision_wpc.py`;
`results/tables/revC_*`). Satellite-derived layers are never treated as ground
truth anywhere in this package. S4 is the low-rice contrast site; contradictory
sites (S3, S4) are reported at full strength.

**Machinery checks (all passed).** At the frozen ±4-day tolerance the recomputed
paired benchmark reproduces `paired_benchmark_pooled.csv` exactly (S0 all-dates
Δz = +0.014; S2 primary/all +0.232; S3 primary −0.029, all +0.042; S4 all
−0.382), and the recomputed frozen-threshold D1 reproduces `d_tests_pooled.json`
exactly (rice-dominant −0.658, mixed −0.411, low-rice −0.133; contrast −0.525).

---

## 1. Crop layers (§4)

### 1a. Is there a newer rice / crop-type map for the Nile Delta or Egypt?

**Verdict: No newer Delta-wide rice or crop-type map for a season after 2023 was
found.** The 20 m Africa Rice Map 2023 (Jiang et al. 2025, *ESSD* 17:1781–1805;
Zenodo 10.5281/zenodo.13729353) remains the most recent open, Delta-wide rice
layer. Findings, in order of relevance:

| Candidate | What it is | Newer than 2023 map? | Usable as a Delta-wide layer? |
|---|---|---|---|
| FAO WaPOR Phase 2, *New crop type mapping data for Egypt* (FAO Agro-informatics dataset page, posted 04/08/2026) | Sentinel-2 crop-type classifications trained on field data collected 15 May 2023 – 15 Oct 2024 (summers 2023 **and 2024**) for three irrigation areas only: Zankalon, Sidi Ghazi (Kafr El Sheikh governorate), Mallawi | Seasons extend to 2024 | **No** — three small areas, not Delta-wide; and no raster is downloadable (interactive share view only; see `data/raw/wapor/README.md` — acquisition already attempted and blocked without an account) |
| Maharjan et al. 2025, *JAG* 141:104668 (DOI 10.1016/j.jag.2025.104668) | ML phenological crop mapping (rice a summer class) across the Nile Basin, Egypt | 2025 paper | **No** — a methods/WUE study; no public raster product was found |
| Maze et al. 2025, *ISPRS J.* 229:239–253 | Sentinel-1+2 LULC classification of the Delta on ~11,000 field samples | Data are 2021/2023 seasons | **No** — no public dataset deposit (see GROUND_DATA_AUDIT §1) |
| Saleh et al. 2025, *Earth* 6(3):80 | Delta crop-type maps for rice/maize/wheat/clover | Seasons **2015–2020** (older) | No — older than the 2023 map |
| ESA WorldCereal | Global 10 m crop products | Public products still the **2021** v100 set; Phase II offers custom processing, no new Egypt product released was found | No (and it has no rice class) |
| RiceExtent v1.0 (global rice extent compilation) | Harmonised compilation of existing national/regional rice maps + WorldCover | Compilation, not a new Egypt season | No — inherits the vintage of its sources for Egypt |
| Africa Rice Map (Jiang et al.) | ESSD paper + Zenodo record checked for updated versions | No post-2023 version found | — (the frozen layer stands) |

### 1b. 2026 rice-probability proxy from retained data (sensitivity stratifier only)

**Rule (transparent, frozen before application).** Per 500 m block, five features
from the retained Sentinel-1 and Sentinel-2 per-block series only — **NISAR is
excluded** because it is the evaluated sensor:

- `vh_min_early`: minimum Sentinel-1 VH (dB), 1 Jun–31 Jul (early-season low =
  flooding-like);
- `vv_min_early`: minimum Sentinel-1 VV (dB), 1 Jun–31 Jul;
- `vh_rise`: median VH Aug–Sep minus `vh_min_early` (post-flooding canopy growth);
- `ndvi_peak`: seasonal maximum Sentinel-2 NDVI;
- `ndvi_peak_doy`: day of year of that maximum (late peak = rice-like).

Each feature is mapped to [0,1] by clipping between its 10th and 90th percentiles
over the **calibration blocks only** (S0+S1 blocks with rice_share_2023 ≥ 0.5 or
< 0.2), oriented so rice-like values score high; **proxy = mean of the five mapped
components**. Percentiles were frozen on S0/S1 and applied unchanged to all sites.
Per-block values: `results/tables/revC_rice_proxy_2026_blocks.csv` (code:
`build_proxy` in `src/09c_revision_wpc.py`). Coverage note: the proxy is defined
for 6,788 of 8,000 blocks; at S1 only 392/1,600 blocks have complete early+mid
Sentinel-1 feature coverage, a direct consequence of S1's 22.6% common mask.

**Circularity control (binding).** The proxy is built from Sentinel-1 and
Sentinel-2 observations that also enter the evaluation (Sentinel-1 is the
benchmark sensor; NDVI is the comparator). The proxy-stratified D1 below is
therefore a **consistency/sensitivity analysis, not independent validation**, and
the proxy is never called ground truth or a 2026 crop map.

**Agreement with the 2023 map (block level):**

| Scope | n blocks | Spearman(proxy, share₂₀₂₃) | AUC vs rice-dominant 2023 | Mean proxy, rice-dom. 2023 | Mean proxy, low 2023 |
|---|---|---|---|---|---|
| Pooled | 6,788 | 0.33 | 0.69 | 0.62 | 0.46 |
| Calibration S0+S1 | 1,992 | 0.39 | 0.67 | — | — |
| Held-out S2+S3+S4 | 4,796 | 0.24 | 0.64 | — | — |
| S0 | 1,600 | 0.34 | 0.65 | 0.62 | 0.41 |
| S1 | 392 | 0.59 | 0.80 | 0.64 | 0.37 |
| S2 | 1,596 | 0.35 | 0.67 | 0.67 | 0.52 |
| S3 | 1,600 | 0.18 | 0.65 | 0.63 | 0.53 |
| S4 | 1,600 | **0.03** | 0.58 | 0.39 | 0.35 |

The proxy is **weak**: it separates 2023 rice-dominant from low-rice blocks only
modestly (AUC 0.64–0.69 out of calibration), barely at S3 (ρ = 0.18), and not at
all at S4 (ρ = 0.03 — expected in part because S4 has almost no rice signal to
detect, but it means the proxy cannot certify S4's strata). It is a greenness/
flooding-*tendency* score, not a rice classifier.

### 1c. D1 RVI stratification under alternative stratifiers (pooled RE ρ)

| Stratifier | Rice-dominant | Mixed | Low-rice | Contrast (dom − low) |
|---|---|---|---|---|
| 2023 share, frozen thresholds 0.2/0.5 | −0.658 (n=1,080) | −0.411 (1,422) | −0.133 (3,229) | **−0.525** |
| 2023 share, thresholds 0.3/0.6 | −0.681 (758) | −0.521 (1,154) | −0.159 (3,819) | −0.522 |
| 2023 share, thresholds 0.1/0.4 | −0.630 (1,451) | −0.318 (1,748) | −0.100 (2,532) | −0.530 |
| **2026 proxy, thresholds 0.2/0.5** | −0.631 (3,339) | +0.208 (2,197) | +0.477 (195) | −1.108 |

Per-site proxy-stratified D1 (RE ρ): S0 −0.85 / −0.23 / +0.23; S1 −0.72 / −0.11 /
+0.52; S2 −0.37 / +0.12 / +0.78; S3 −0.75 / −0.41 / +0.08; **S4 +0.69 / +0.69 /
+0.59 (all strata positive — the S4 reversal survives proxy stratification)**.
Two cautions on the pooled proxy row: the proxy ≥ 0.5 class is far more inclusive
than the 2023 rice-dominant class (3,339 vs 1,080 blocks) and the proxy-low class
rests on only 195 blocks, so the pooled proxy contrast (−1.11) is **not**
comparable in magnitude to the 2023 contrast and is inflated by the proxy's own
NDVI-peak feature (circularity, §1b). The defensible reading is directional: the
monotone rice-gradient ordering reappears under an independently-computed (but
not independently-observed) stratifier at S0–S3, and S4 remains positive in every
stratum under both stratifiers.

**Misclassification simulation.** Model: in each of 200 draws, a fraction *p* of
blocks has its 2023 share replaced by its site-mean share (rotation toward the
local mean — the direction real rotation/classification error pushes extreme
shares), plus N(0, 0.05) jitter, clipped to [0,1]; D1 recomputed per draw.

| Error rate *p* | Contrast median | 95% range of draws | Draws with contrast < 0 | Rice-dom. ρ median | Low-rice ρ median |
|---|---|---|---|---|---|
| 10% | −0.529 | [−0.545, −0.512] | 200/200 | −0.657 | −0.128 |
| 20% | −0.535 | [−0.552, −0.515] | 200/200 | −0.657 | −0.122 |
| 30% | −0.543 | [−0.561, −0.520] | 200/200 | −0.658 | −0.116 |

**Verdict (§4).** The principal D1 conclusion — a monotone RVI–NDVI gradient from
≈ −0.66 in rice-dominant to ≈ −0.13 in low-rice blocks — **survives** alternative
thresholds (contrast −0.52 to −0.53), survives up to 30% simulated
rotation/classification error (contrast ≈ −0.53 to −0.54 in 100% of draws), and is
directionally consistent under the 2026 proxy at S0–S3 with the S4 reversal
intact. **However**, because no newer map exists and the proxy is weak
(AUC ≈ 0.69; ρ ≈ 0.03 at S4), conclusions must remain stated as **historical
(2023) rice-share gradients**, exactly as the frozen manuscript does; the proxy
must not be used to relabel any block as 2026 rice.

> **Suggested manuscript text (§5.4 / Supplement; POST HOC).** "No rice or
> crop-type map covering the Delta for a season after 2023 was available at
> revision (the FAO WaPOR Egypt crop-type layers extend field campaigns to
> summer 2024 but cover three irrigation areas only and are not distributed as
> rasters). In a post hoc sensitivity analysis, D1 was repeated under (i)
> alternative rice-share thresholds (0.3/0.6 and 0.1/0.4: pooled stratum
> contrast −0.52 and −0.53, against −0.52 frozen), (ii) a simulation in which
> 10–30% of blocks had their 2023 share re-drawn toward their site mean
> (contrast −0.53 to −0.54 in all 200 draws at every rate), and (iii) a
> rule-based 2026 rice-probability proxy built from Sentinel-1 flooding and
> Sentinel-2 phenology features (NISAR excluded; block-level agreement with
> the 2023 map AUC 0.69, Spearman 0.33), under which the gradient ordering
> reappeared at S0–S3 and the S4 reversal persisted in all strata. Because
> the proxy is derived from sensors that also enter the evaluation, (iii) is
> a consistency check, not independent validation. All rice-gradient
> statements in this article therefore remain statements about the
> historical 2023 rice-share gradient."

---

## 2. Beheira (S3) and Menoufia (S4) contrasts (§8, exploratory)

### 2a. Soil texture and elevation

SoilGrids 2.0 (REST API v2.0, accessed 2026-12-01; 0–30 cm thickness-weighted
means of the 0–5/5–15/15–30 cm layers, % by mass) and Open-Meteo/Copernicus-DEM
elevation (3×3 grid, ±0.06° around each centre). Full record:
`revC_soilgrids.json`, `revC_soil_elevation.json`.

| Site | Clay % | Sand % | Silt % | Elevation (m) |
|---|---|---|---|---|
| S0 Kafr El Sheikh | no-data pixel at centre | — | — | 2–6 |
| S1 Dakahlia | not obtained (API timeouts) | — | — | 3–6 (two 13–15 m cells, likely urban DEM artefacts) |
| S2 Damietta | 35.7 | 36.4 | 28.0 | −1 to 2 |
| **S3 Beheira** | **29.9** | **39.3** | 30.9 | 1–4 |
| **S4 Menoufia** | **37.2** | **35.8** | 26.9 | **10–17** |

**Limitations (stated plainly).** The SoilGrids REST API was intermittently
unreachable through the sandbox proxy (ISRIC also flags the beta API as paused at
times): centre queries succeeded for S2–S4 only; S0's exact centre is a SoilGrids
no-data pixel; S1 timed out on all retries; **the planned coarse SoilGrids grids
over the S3/S4 windows could not be completed** and are reported as not obtained.
SoilGrids is a modelled 250 m global product, not field measurement. The centre
contrast that *was* obtained is directionally consistent with the design
expectation: S3 is the sandiest, least clay-rich of the three measured centres
(sand 39.3%, clay 29.9%), S4 the most clay-rich (37.2%) — but a single centre
pixel cannot characterise a 20 × 20 km window, and no within-window soil gradient
claim is made from it.

### 2b. Subregion trajectories

**S3 split (documented crude rule):** block column < 20 = western half
(reclaimed-fringe side, toward Nubaria); ≥ 20 = eastern half (old-alluvial side,
Damanhur). This is a geographic proxy for the design's clay→sand crossing, nothing
more.

| S3 subregion | n blocks | Mean rice share 2023 | E1 RVI RE ρ | HH range (dB) | HV range (dB) | RVI seasonal range |
|---|---|---|---|---|---|---|
| East (old alluvial) | 727 | 0.065 | **−0.668** | −8.7 → −4.7 | −18.9 → −15.9 | 0.26–0.43 |
| West (reclaimed side) | 761 | 0.078 | **−0.652** | −9.4 → −6.2 | −18.4 → −16.3 | 0.35–0.54 |

The subregions differ in *level* — western HH sits ≈ 1.5 dB below eastern HH at
peak season and western RVI runs ≈ 0.1 higher — but **the RVI–NDVI association is
equally negative in both (−0.65 vs −0.67)**. The west/east soil-geography split
therefore does **not** separate S3's RVI behaviour.

**S4 split:** block row < 20 = northern (Quesna) half; ≥ 20 = southern (Shibin El
Kom) half. E1 RVI RE ρ: north **+0.679** (n=681), south **+0.676** (n=605) —
identical; the positive RVI behaviour is window-wide at S4, not a subregional
artefact.

**S4's 56 rice-dominant blocks (2023 share ≥ 0.5) — what are they?** They are
concentrated in the **north-east/east of the window** (centroid row 14.7, col
31.6, against 18.8/18.3 for the remaining panel blocks; columns up to 39, the
eastern edge toward Quesna and the El Gharbia border), and compositionally they
are ordinary good cropland: WorldCover cropland 0.89 (rest: 0.80), built-up 0.03
(rest: 0.07), tree cover 0.07 (rest: 0.13), water ≈ 0. They are plausibly genuine
2023 rice spillover at the edge of the neighbouring rice governorate (or
map-edge classification), **not** water/urban contamination — and their RVI
association is positive (+0.57 frozen D1), like the rest of S4.

### 2c. Plausible-explanation assessment (exploratory)

**(i) S3's negative RVI despite low rice (window rice share 0.068).**
- *Soil texture:* S3's centre is the sandiest measured (sand 39.3%, clay 29.9%),
  consistent with a stronger surface/moisture term in HH — but the within-window
  test cuts against a purely geographic-soil explanation: the old-alluvial east
  is as negative (−0.67) as the reclaimed west (−0.65). If reclaimed sand were
  the driver, the east should have behaved like other old-clay sites' low-rice
  strata; it did not.
- *What the trajectories do show:* S3's HH rises ≈ +4.0 dB (east) into peak
  season — an HH-led seasonal cycle of rice-belt magnitude — at a site whose
  summer mixture (Cyran calendar + design doc) is cotton/maize/orchards with
  perennial canal irrigation. A Delta-wide HH-led response to *irrigation
  itself* (canal/basin watering of non-rice crops raising surface moisture in
  phase with greenness) is consistent with everything observed at S3 and with
  the pooled D2/D6 pattern; rice flooding is then a strong special case, not
  the only route to a negative RVI.
- *Reclamation age / drainage:* S3 is low-lying (1–4 m) with a reclaimed fringe
  whose drainage is younger and less complete; retained surface water after
  irrigation would amplify exactly the HH surface term. This remains a
  hypothesis — no drainage layer is retained in the repo.
- *Crop mixture:* orchards increasing toward the fringe add a woody volume
  component whose seasonal HV course differs from annual crops; not separable
  with retained layers.
**Assessment:** rice share alone is falsified as the complete explanation (as the
frozen manuscript already states); the WP-C evidence narrows it further — the
anomaly is window-wide at S3 across the soil-geography split, which favours a
*site-wide irrigation/moisture-regime* account over a *reclaimed-sand patch*
account. Neither is proven; both are stated as hypotheses.

**(ii) S4's positive RVI even in rice-dominant blocks.**
- The 56 blocks are real cropland in the window's north-east (§2b), so the
  result is not a masking artefact.
- S4 is the highest, best-drained window (10–17 m, southern apex), the most
  clay-rich measured centre (37.2%), and a maize/cotton system with **no paddy
  flooding by policy** (Menoufia is not a rice-designated governorate). If any
  of those 56 blocks grew rice in 2026, it was not under the northern-Delta
  allotment regime; if they rotated to maize/cotton (the S4 norm), their 2026
  behaviour is simply S4 behaviour — which is positive in *every* stratum and
  subregion. The parsimonious reading: **the sign of RVI–NDVI tracks the
  water regime (flooding/irrigation practice), not the 2023 crop label**, and
  S4's "rice-dominant" stratum is where label and regime most plausibly
  diverge (rotation + policy). This strengthens, rather than weakens, the
  paper's bounded interpretation — and it is also why §1's recommendation
  (historical-gradient language) matters.

> **Suggested manuscript text (§5.1; POST HOC/exploratory).** "Two post hoc
> checks bound the S3/S4 exceptions. At S3, splitting the window into its
> western (reclaimed-fringe) and eastern (old-alluvial) halves — a crude
> geographic proxy for the design's soil crossing — leaves the RVI
> association equally negative in both (−0.65 and −0.67), although absolute
> HH levels differ by ≈1.5 dB; SoilGrids centre values are directionally
> consistent with the design (S3 sand 39%, clay 30%, the sandiest of the
> measured centres; S4 clay 37%), but the within-window split does not
> support a reclaimed-sand explanation of S3's anomaly, favouring instead a
> site-wide irrigation/moisture-regime account that this study cannot
> separate further. At S4, the 56 historically rice-dominant blocks are
> ordinary cropland (89% WorldCover cropland) concentrated in the window's
> north-east, and their positive RVI association matches the rest of S4
> (north +0.68, south +0.68): the sign of the RVI association tracks the
> water regime rather than the 2023 crop label."

---

## 3. Sentinel-1 benchmark — matching-tolerance sensitivity (§11)

Panels were rebuilt from the retained per-block series at each optical-matching
tolerance (step-05 `match_dates` with max_gap = tol, applied to **both** the
NISAR primary panel and the Sentinel-1 series), with the 05c paired machinery
unchanged. **All tolerances are reported; none is selected.** Full table:
`revC_benchmark_tolerance.csv`.

Paired Fisher-z difference (NISAR HV − S1 VH; positive = NISAR stronger):

| Site | Geometry | ±2 d | ±4 d (frozen) | ±7 d |
|---|---|---|---|---|
| S0 | primary | too few paired blocks | too few | too few |
| S0 | all-dates | +0.014 [−0.022, +0.051] (849 blk) | +0.014 [−0.022, +0.051] | +0.014 [−0.022, +0.051] |
| S1 | primary | too few | too few | too few |
| S1 | all-dates | too few | too few | too few |
| S2 | primary | +0.232 [+0.168, +0.299] (518) | +0.232 [+0.168, +0.299] | +0.232 [+0.168, +0.299] |
| S2 | all-dates | +0.232 | +0.232 | +0.232 |
| S3 | primary | −0.029 [−0.106, +0.045] (888) | −0.029 [−0.106, +0.045] | −0.029 [−0.106, +0.045] |
| S3 | all-dates | **−0.019 [−0.050, +0.013]** (722) | +0.042 [+0.000, +0.079] | **+0.245 [+0.202, +0.284]** (722; 14,472 blk-dates) |
| S4 | primary | too few | too few | too few |
| S4 | all-dates | −0.382 [−0.425, −0.339] (649) | −0.382 [−0.425, −0.339] | −0.382 [−0.425, −0.339] |

**Reading.** At 28 of 30 site×geometry cells the result is *identical* across
tolerances, because realised NISAR/S1↔optical gaps are ≤ 2 days almost
everywhere (frozen matching-gaps table), so the tolerance never binds. The single
exception is the **S3 all-dates sensitivity**, which swings from −0.019 (±2 d)
through +0.042 (±4 d) to +0.245 (±7 d) — not because new dates enter (the ±7 d
run has *fewer* paired block-dates, 14,472 vs 14,880), but because the greedy
nearest-unused-optical matching reassigns optical dates when the window widens,
changing which S1 series each block-date pairs with. Conclusions: (1) the
confirmatory **primary-geometry** benchmark (estimable only at S2 and S3, as the
manuscript states) is completely tolerance-insensitive; (2) the S3 all-dates
number is a matching-assignment artefact-prone sensitivity and should be quoted,
if at all, with its tolerance range [−0.02, +0.25]; (3) no tolerance changes any
sign or any conclusion elsewhere.

**Realised NISAR↔Sentinel-1 acquisition time differences** (paired block-dates at
the frozen tolerance, before the ≥4-dates-per-block filter;
`revC_nisar_s1_time_gaps.csv`): the two sensors **never share a calendar day** in
the paired set (same-day fraction 0.0 in every cell). Median |NISAR − S1| is
1 day (S2, S4 all-dates), 2 days (S0, S1, S4 primary), and 3 days at S3 primary
geometry (NISAR systematically ≈ 3 days after the primary-orbit S1 pass);
maximum |difference| anywhere is 3 days; ≥ 90% of pairs are within 2 days except
S3 primary (20% within 2 days, 100% within 4). The benchmark therefore compares
series offset by a consistent 1–3 days, not coincident acquisitions — worth one
explicit sentence in §3.4/§4.5.

> **Suggested manuscript text (§4.5 or Supplement; POST HOC).** "In a post hoc
> sensitivity analysis the paired benchmark was recomputed with optical
> matching tolerances of ±2 and ±7 days around the frozen ±4 days. The
> primary-geometry estimates were unchanged at every tolerance (S2 +0.232;
> S3 −0.029), as were all all-dates estimates except S3, where greedy
> date reassignment moved the sensitivity estimate from −0.02 (±2 d) to
> +0.25 (±7 d); we therefore report the S3 all-dates figure only with that
> range. Realised NISAR–Sentinel-1 separations in the paired set are 1–3
> days (median 1–3 by site and geometry; the sensors share no calendar day),
> so the benchmark compares near-coincident, not coincident, series."

---

## 4. Resolution and masks (§14)

### 4a. Pixel-median vs RVI-of-medians, all sites (panel E1, primary track)

Per-block E1 RVI RE ρ under both retained definitions (`revC_pixel_vs_aggregated_rvi.csv`):

| Site | Pixel-median RVI | RVI-of-medians | Δ (pixel − of-medians) | Sign change? |
|---|---|---|---|---|
| S0 | −0.717 [−0.740, −0.693] | −0.680 [−0.705, −0.654] | −0.037 | No |
| S1 | −0.567 [−0.632, −0.495] | −0.590 [−0.651, −0.521] | +0.023 | No |
| S2 | −0.232 [−0.267, −0.197] | −0.158 [−0.194, −0.121] | −0.074 | No |
| S3 | −0.660 [−0.682, −0.637] | −0.624 [−0.648, −0.599] | −0.036 | No |
| S4 | +0.677 [+0.666, +0.689] | +0.672 [+0.660, +0.683] | +0.006 | No |

Aggregation order changes no sign and at most 0.074 in magnitude (S2, the weakest
site). **Definition note (flagged for correction):** in the frozen code
(`05b._fix_valid_frac`) the panel `rvi` column behind the headline E1 is set to
`rvi_pixel_median`, and the recomputed pixel-median values above reproduce the
frozen `panel_audit_*.json` E1_rvi exactly at all five sites. The manuscript
§4.3 wording ("RVI computed as the median of per-pixel RVI rather than from
block-median γ⁰…") describes the S0 *regional* check; whichever definition the
text intends as headline, the other gives the same conclusions — but the text
and the code should be made to agree on which is which.

### 4b. Cropland-eligibility threshold sensitivity (WorldCover cropland ≥ 40% / 60%; frozen 50%)

Panels rebuilt from retained per-block data + `worldcover_shares.csv`,
reproducing the other 05b eligibility rules exactly (support ≥ 80% of in-mask
cells on ≥ 80% of dates; mask_share ≥ 0.5; ≥ 4 dates).

| Threshold | S0 E1 RVI (n) | S1 (n) | S2 (n) | S3 (n) | S4 (n) | Pooled D1 contrast |
|---|---|---|---|---|---|---|
| 40% | −0.712 (1,501) | −0.558 (324) | −0.231 (1,253) | −0.656 (1,507) | +0.674 (1,375) | −0.543 |
| 50% (frozen) | −0.717 (1,468) | −0.567 (318) | −0.232 (1,188) | −0.660 (1,488) | +0.677 (1,286) | −0.525 |
| 60% | −0.725 (1,410) | −0.581 (295) | −0.225 (1,053) | −0.663 (1,454) | +0.682 (1,174) | −0.508 |

Site E1 RVI moves by ≤ 0.014 and the pooled D1 contrast by ≤ 0.02 across the
40–60% range. **The eligibility threshold is immaterial to every conclusion.**

### 4c. Common-mask exclusion: retained vs excluded blocks

Retained = frozen primary-panel blocks; excluded = the other blocks of the
1,600-block window (means over blocks; `revC_retained_vs_excluded.csv`):

| Site | Retained / excluded | Rice share retained | Rice share excluded | Cropland ret. / excl. | Built-up ret. / excl. | Water ret. / excl. |
|---|---|---|---|---|---|---|
| S0 | 1,468 / 132 | 0.476 | 0.072 | 0.89 / 0.22 | 0.08 / **0.73** | 0.002 / 0.001 |
| S1 | **318 / 1,282** | **0.617** | **0.263** | 0.86 / 0.69 | 0.08 / 0.23 | 0.002 / 0.019 |
| S2 | 1,188 / 412 | 0.216 | 0.094 | 0.78 / 0.41 | 0.07 / 0.28 | 0.002 / **0.069** |
| S3 | 1,488 / 112 | 0.072 | 0.018 | 0.88 / 0.27 | 0.08 / 0.58 | 0.001 / 0.014 |
| S4 | 1,286 / 314 | 0.107 | 0.015 | 0.80 / 0.26 | 0.07 / 0.57 | 0.001 / 0.010 |

The mask+eligibility pipeline systematically retains rice-richer, crop-purer
blocks and excludes built-up-dominated blocks (excluded built-up means 0.23–0.73)
— expected, since eligibility requires ≥ 50% cropland, but it means **panels are
not random samples of their windows**. The Dakahlia case is the important one:
the 1,282 excluded S1 blocks are still 69% cropland with rice share 0.263 — the
common optical mask (22.6% coverage) discards a large, genuinely rice-growing
part of the S1 window, and the retained 318 blocks are substantially rice-richer
(0.617) than the window they represent. S1's per-site estimates should therefore
be read as applying to its cloud-free, rice-heavy subset (the frozen LOSO
sensitivity already shows pooled conclusions survive dropping S1 entirely).
At S2 the excluded set carries the window's water (mean water share 0.069 vs
0.002 retained) — the mask is doing its intended job against the aquaculture/
lake fringe.

### 4d. WorldCover-2021 static-mask caveat, quantified

Of the frozen panel blocks, the fraction whose WorldCover-2021 composition
includes classes that plausibly changed by 2026 (built-up or water ≥ 10% of the
block — new construction, pond conversion): **S0 30.0%, S1 27.7%, S2 27.7%,
S3 33.0%, S4 26.4%** of panel blocks; built-up ≥ 25% alone: 6.5–12.9%. These
blocks pass the ≥ 50% cropland rule on their 2021 composition; if built-up
expanded into them by 2026, their 2026 radar/optical series partly sample
non-crop surfaces, diluting (not reversing) crop-panel associations. This is a
dilution caveat on magnitudes, stated quantitatively; no new mask is proposed.

### 4e. 250 m feasibility statement (for the log)

**Not computable from retained products — verdict unchanged from step 08, now
costed.** Retained per-block products store 500 m block medians only
(`per_block_nisar_*.csv`, `per_block_optical_*.csv`, `per_block_sentinel1_*.csv`);
`data/raw/` contains no NISAR/Sentinel pixel rasters (only the rice-2023 and
WaPOR reference material), and a 250 m median cannot be recovered from a 500 m
median. Reprocessing cost: steps 02–04 would have to be re-run end-to-end —
113 NISAR granule-site instances (S0 26, S1 26, S2 16, S3 19, S4 26), 45–86
Sentinel-2 dates and 29–77 Sentinel-1 dates per site, each re-streamed from
Earthdata/Planetary Computer (step 04 is the credentialed, proxy-fragile route),
producing 6,400 blocks/site. Per-granule processing times were not logged
individually; the original multi-site steps 02–04 occupied the better part of
2026-11-30 → 2026-12-01 wall-clock including restart recovery
(`docs/PIPELINE.md`, Workstream J). **Honest verdict: a 250 m repeat is a
multi-hour-to-day reprocessing campaign with a credentialed download step, not
a revision-stage computation; the 500 m conclusions already have 1 km/2 km
aggregation support (step 08) and the pixel-vs-aggregated check (§4a) bounds
the within-block aggregation question directly.**

> **Suggested manuscript text (§5.4; POST HOC).** "Post hoc mask and
> aggregation sensitivities (Supplement) leave every conclusion unchanged:
> RVI computed from block-median γ⁰ rather than as the median of per-pixel
> RVI changes site E1 by at most 0.07 with no sign change at any site;
> cropland-eligibility thresholds of 40% and 60% (frozen: 50%) move site
> E1 RVI by ≤0.014 and the pooled D1 contrast by ≤0.02; and the retained
> panels are rice-richer than their windows (most sharply at Dakahlia,
> where the 22.6%-coverage common mask retains blocks of mean rice share
> 0.62 against 0.26 in the excluded, still 69%-cropland remainder), so
> site estimates describe each window's cloud-free cropland subset. Exact
> 250 m block medians are not computable from the retained products, which
> store 500 m block medians only."

---

## 5. File inventory (all NEW, prefix revC_)

- `src/09c_revision_wpc.py` — all computations (Tasks 1b/1c, 2b, 3, 4a–4d).
- `results/tables/revC_summary.json` — full machine-readable results.
- `results/tables/revC_rice_proxy_2026_blocks.csv` — per-block proxy + features.
- `results/tables/revC_benchmark_tolerance.csv`, `revC_nisar_s1_time_gaps.csv`.
- `results/tables/revC_pixel_vs_aggregated_rvi.csv`, `revC_retained_vs_excluded.csv`.
- `results/tables/revC_soilgrids.json`, `revC_soil_elevation.json` — §2a records
  with API limitations.
- `docs/REVISION_WPC.md` — this report.
