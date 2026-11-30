# Sites and Statistical Design — Undula NISAR Paper Expansion (Workstream C)

Status: design document feeding `docs/ANALYSIS_PLAN_V2.md`. Site coordinates and the
statistical specifications below are **to be frozen in Analysis Plan v2 before any
expanded (v2) results are read**. Nothing in this document is a result; crop-mix
statements are expectations from published sources, to be verified per site from the
crop-composition data actually used in the analysis (Section 4.5), and NISAR track
identifiers are to be confirmed by catalogue query (Section 2.4) — not assumed.

Conventions: all windows are 20 × 20 km, centred as listed, snapped to the UTM
zone 36N grid used in v1 before freezing. "Summer" = the May–October season,
"winter" = the November–April season, following the Egyptian crop calendar
(winter: wheat, berseem, faba bean, sugar beet; summer: rice, maize, cotton)
[GYGA-Egypt; BRICS-Egypt]. In the Delta the sugar crop is **sugar beet, not
sugarcane**: cane is grown primarily in Upper Egypt, whereas beet production is
concentrated in the northern Delta, including Kafr El Sheikh and Dakahlia
[USDA-Sugar-2001]. Any site description that lists sugarcane for a Delta window
is an error and must not propagate into the manuscript.

---

## 1. Design logic for site selection

The v1 design (one site, one regional median per date, n = 8 dates) cannot
separate three things a Q1/Q2 reviewer will immediately conflate:

1. a genuine canopy (volume-scattering) response to vegetation growth;
2. a soil-moisture / irrigation / flooding (surface and double-bounce) response
   that happens to be seasonal at the same time; and
3. the trivial correlation of any two inverted-U seasonal curves.

Site selection is therefore a **contrast design**, not a "more of the same"
replication. Sites are chosen to vary, as independently as the Delta allows:

- **Rice (flooded-paddy) share** — rice is the only major Delta summer crop
  grown under standing water, so it is the strongest lever on the
  surface/double-bounce explanation. Rice planting in Egypt is administratively
  restricted to designated northern Delta governorates [USDA-GAIN-2021;
  IRRI-RIICE-2022], which creates a real north–south rice gradient to exploit.
- **Non-rice summer mix** (cotton vs maize dominance) — tall, structured,
  non-flooded canopies where a volume-scattering signal should appear cleanly
  if it exists.
- **Water / aquaculture / salinity fraction** — coastal northern windows carry
  open water, fish ponds and saline soils that stress-test masking and the
  surface-scattering explanation [SciRep-KES-2025].
- **Soil / land-history contrast** — old alluvial clay lands vs reclaimed
  sandy fringe, which changes surface roughness and moisture behaviour at
  equal NDVI.
- **Winter mix** — wheat vs berseem (clover) dominance, plus sugar beet in the
  north: a second, independent phenological cycle with no flooded crop, i.e.
  a built-in control season for the flooding explanation.

All sites are fully irrigated Nile Delta farmland (rainfall is negligible for
summer water supply; irrigation is canal-based), so "irrigation regime"
contrasts below refer to *flooding practice and water delivery context*
(paddy flooding, basin/canal perennial irrigation of non-rice crops, drainage
and salinity), not rain-fed vs irrigated contrasts, which do not exist here.

### 1.1 Reference site (retained from v1)

| ID | Site | Centre | Role |
|---|---|---|---|
| S0 | Kafr El Sheikh (El Hamoul–Sidi Salem plain) | 31.10 N, 30.95 E | v1 site; rice + sugar beet + cotton. Kafr El Sheikh governorate is reported as contributing about 30% of Egypt's rice production and ranking first in sugar beet production and second in cotton [SciRep-KES-2025]; it also carries extensive aquaculture around Lake Burullus [WAS-KES]. Retained unchanged so v2 is a strict superset of v1. |

---

## 2. Proposed additional sites

### S1 — Mansoura–Belqas, Dakahlia (east-central Delta, rice-heavy old lands)

- **Centre:** 31.08 N, 31.42 E (window spans approx. 30.99–31.17 N,
  31.31–31.53 E; Mansoura city at the southern edge, Belqas in the north).
- **Summer crops (expected):** rice dominant, with maize and cotton.
  Dakahlia is one of the two largest rice governorates: in the MWRI 2021
  allotments for early-maturing rice varieties it received 76,671 ha, second
  only to Kafr El Sheikh's 79,716 ha [USDA-GAIN-2021], and the IRRI/ESA rice
  mapping describes Dakahlia as ranked first in the Delta in rice production
  and harvested area in its study period [IRRI-RIICE-2022]. A sugar beet
  factory at Belqas anchors a beet belt in the north of the governorate
  [USDA-Sugar-2001].
- **Winter crops (expected):** wheat and berseem, with sugar beet in the
  northern part of the window (beet planting windows Aug–Nov, harvest
  Feb–May [GYGA-Egypt]).
- **Land-cover mix rationale:** the closest analogue to S0 (old clay lands,
  rice-heavy, Damietta-branch irrigation) — deliberately so. S0 vs S1 is the
  *replication pair*: if the v1 association is a Kafr El Sheikh artefact, it
  should fail here; if it is a Delta rice-belt phenomenon, it should recur.
  Urban fraction is non-trivial (Mansoura) and is a masking stress test, not
  a target.
- **Contrast provided:** replication at high rice share, different irrigation
  branch (Damietta vs Rosetta) and different local drainage context than S0.

### S2 — Kafr Saad–Faraskur, Damietta (coastal north-east, rice + water + salinity)

- **Centre:** 31.28 N, 31.70 E (window spans approx. 31.19–31.37 N,
  31.59–31.81 E; Damietta city and port at the northern edge, the western
  shore of Lake Manzala at the eastern edge).
- **Summer crops (expected):** rice as the leading field crop, with maize and
  vegetables. Damietta is a designated rice governorate (17,640 ha allotted
  for early-maturing varieties in 2021 — a smaller absolute area than S0/S1
  because the governorate itself is small [USDA-GAIN-2021]); FAO's rice
  profile historically lists Damietta among the main producing zones
  [FAO-Rice-Egypt].
- **Winter crops (expected):** wheat, berseem, and vegetables; some sugar beet.
- **Land-cover mix rationale:** this is the **water-and-salinity end-member**.
  The window deliberately includes a high fraction of non-cropland: Lake
  Manzala shore, fish ponds/aquaculture, canals, the Damietta urban/port
  area, and low-lying saline coastal soils. The northern Delta strip is
  characterised by saline groundwater from seawater intrusion, and salinity
  increases toward the coast [IRRI-RIICE-2022; SciRep-KES-2025]. Rice is
  grown there partly *because* it tolerates the ponded leaching regime.
- **Contrast provided:** maximal surface-water / surface-scattering exposure.
  Pre-specified use: (a) masking validation — if the pipeline leaks water or
  aquaculture pixels into "cropland" blocks, it shows here first; (b) the
  flooding/double-bounce hypothesis (Section 5) predicts its strongest HH
  anomalies in this window; (c) salinity-suppressed NDVI at equal flooding
  decouples NDVI from water status, which no inland site can do.

### S3 — Damanhur–Abu El Matamir / Nubaria fringe, Beheira (west Delta, old lands → reclaimed fringe)

- **Centre:** 30.95 N, 30.42 E (window spans approx. 30.86–31.04 N,
  30.31–30.53 E; Damanhur at the north-eastern corner, Abu El Matamir in the
  centre, the reclaimed-land fringe toward Nubaria at the western edge).
- **Summer crops (expected):** a genuinely mixed belt — rice (Beheira
  allotted 44,793 ha of early-maturing rice in 2021, well below Kafr El
  Sheikh and Dakahlia [USDA-GAIN-2021]), cotton, and maize, with vegetables
  and orchards increasing toward the reclaimed fringe.
- **Winter crops (expected):** wheat and berseem dominant; sugar beet in the
  northern/reclaimed parts (beet is specifically associated with the
  northern Delta and newly reclaimed land, partly for its salinity
  tolerance [USDA-Sugar-2001]).
- **Land-cover mix rationale:** the **soil/land-history contrast**. Within
  one window the design crosses from old alluvial clay (east) to reclaimed
  sandy soils (west). At equal crop and NDVI, sandy reclaimed soils differ
  in surface roughness, drainage and moisture dynamics — exactly the surface
  term of the water-cloud model (Section 5.3). If backscatter–NDVI agreement
  is purely canopy-driven, it should survive this soil crossing; if it is
  partly a soil-moisture artefact, the residuals should organise along the
  old-land/reclaimed boundary.
- **Contrast provided:** intermediate rice share + within-site soil gradient;
  also the westernmost site, balancing the Rosetta-branch side of the Delta
  against S1/S2 on the Damietta side.

### S4 — Shibin El Kom–Quesna, Menoufia (southern Delta apex, no-rice control)

- **Centre:** 30.62 N, 30.95 E (window spans approx. 30.53–30.71 N,
  30.84–31.06 E; Shibin El Kom in the centre, Quesna in the north-east,
  Tanta outskirts beyond the northern edge).
- **Summer crops (expected):** maize and cotton dominant, with potatoes and
  summer vegetables; **rice essentially absent by policy** — Menoufia is not
  among the nine governorates designated for rice cultivation in the MWRI
  decree reported by USDA GAIN (Alexandria, Beheira, Gharbia, Kafr El
  Sheikh, Dakahlia, Damietta, Sharkia, Ismailia, Port Said)
  [USDA-GAIN-2021]. This expectation must still be verified from the
  crop-composition data (Section 4.5); if non-trivial rice is found in the
  window, the site is re-labelled "low-rice" and the contrast is analysed
  as a gradient, not a binary control.
- **Winter crops (expected):** wheat and berseem dominant (the standard
  Delta winter pair [GYGA-Egypt; BRICS-Egypt]), potatoes, and vegetables;
  negligible sugar beet relative to the northern sites.
- **Land-cover mix rationale:** the **no-flooding control**. Dense, small,
  fragmented smallholder fields, perennial canal irrigation, no paddy
  flooding stage, no coastal salinity, no large open-water bodies, and a
  substantial peri-urban fraction. Maize (tall, high-biomass, planted
  mid-April–mid-May [GYGA-Egypt]) and cotton (long season, 160–170 days
  after sowing [GYGA-Egypt]) give the volume-scattering hypothesis its
  cleanest possible Delta test.
- **Contrast provided:** decisive for Section 5. If the negative RVI–NDVI
  association of v1 is a paddy-flooding/double-bounce phenomenon, it should
  weaken or reverse in S4. If it appears at full strength in S4, the
  explanation must be sought in canopy/soil-moisture physics common to
  non-flooded crops, and the manuscript's mechanism claim changes
  accordingly. Either outcome is publishable; the design does not depend
  on which occurs.

### Reserve site (only if a primary site fails the pre-freeze checks)

| ID | Site | Centre | Trigger |
|---|---|---|---|
| S5 | Zagazig–Husseiniya, Sharqia | 30.68 N, 31.55 E | Substitute if any of S1–S4 fails the land-fraction or NISAR-coverage check in Section 2.4. Sharqia is rice-designated (53,697 ha early-maturing allotment, 2021 [USDA-GAIN-2021]) with a strong maize/cotton belt in its south — a mixed, eastern replacement, not a like-for-like swap; any substitution is documented in the frozen plan. |

### 2.1 Contrast summary

| Site | Rice share (expected) | Other summer | Winter emphasis | Water/salinity | Soil | Primary design role |
|---|---|---|---|---|---|---|
| S0 Kafr El Sheikh | High | Cotton, sugar beet area | Wheat, berseem, beet | Moderate (Burullus fringe N of window) | Old clay | v1 reference |
| S1 Dakahlia | High | Maize, cotton | Wheat, berseem, beet (N) | Low–moderate | Old clay | Replication pair |
| S2 Damietta | High (small governorate) | Maize, vegetables | Wheat, berseem, veg. | **High** — lake shore, ponds, coast | Clay → saline coastal | Water/salinity end-member, masking test |
| S3 Beheira | Intermediate | Cotton, maize, orchards | Wheat, berseem, beet | Low | **Clay → reclaimed sand** | Soil contrast |
| S4 Menoufia | **~None (policy)** | **Maize, cotton**, potato/veg. | Wheat, berseem | Low | Old clay, fragmented fields | No-flooding control |

### 2.2 Crop-calendar anchors (for date alignment, not results)

From the Global Yield Gap Atlas Egypt crop calendars for the Nile Delta
[GYGA-Egypt]: wheat sown 10–30 Nov, harvested 15 Apr–10 May; rice sown
1 May–15 Jun; maize sown 15 Apr–15 May; cotton sown 15 Apr–15 May with
160–170 days to harvest; berseem sown Sep–Oct and cut repeatedly (first cut
40–45 days after sowing, then every 30–35 days) until Apr–Jun; sugar beet
sown in three windows Aug–Nov, harvested Feb–May. These windows define the
pre-specified phenological stages used in Section 5 (e.g. rice
transplant/flooding in May–Jun precedes the v1 June start — v2 must include
May NISAR dates for the summer season or state explicitly that the flooding
stage is left-censored).

### 2.3 What is *not* claimed

No governorate statistic above is a measurement of any 20 × 20 km window.
Window-level crop fractions come only from the analysis data (Section 4.5).
Governorate figures are used solely to justify *where to look*.

### 2.4 Expected NISAR track coverage and pre-freeze verification

NISAR's observation plan is systematic: L-band imaging of land and ice on
both ascending and descending passes with a 12-day exact repeat, >240 km
swath, and Background Land mode in dual-pol HH/HV [NISAR-ObsPlan;
NISAR-AMS]. At Delta latitudes (~31 N) every proposed window therefore
expects:

- at least one ascending and one descending track covering the full window
  every 12 days, in the same HH/HV dual-pol mode as v1 (v1 used ascending
  track 129_A_017 over S0);
- per site-season, of order 12–15 usable dates per geometry for summer
  (May–Oct) and a similar count for winter (Nov–Apr), before quality
  exclusions — i.e. roughly double the v1 matched sample *per site-season*
  once Sentinel-2 supplements Landsat on the optical side.

These are expectations from the mission plan, **not** verified availability.
Before the plan freezes, Workstream A must, for each site: (1) query ASF for
Validated GCOV granules for both seasons and both geometries and record
track/frame IDs and counts in the frozen plan; (2) fix, per site, one
**primary geometry** (the track with the most complete coverage; ascending
preferred for continuity with v1) — mixing geometries within a site-season
series is prohibited because incidence-angle differences alias into
backscatter seasonality; the other geometry is a pre-specified sensitivity
analysis; (3) verify the window's valid agricultural land fraction after
masking (target ≥ 50% cropland blocks, Section 3.1); a site failing (1) or
(3) is replaced by S5 or dropped, with the decision and reason logged
*before* any outcome data are examined, per v1 frozen-plan discipline.

---

## 3. Panel design: units, blocks, series

### 3.1 Spatial unit: 500 m blocks (primary), fields where available

- **Primary unit: a fixed 500 × 500 m block** on the site UTM grid
  (1,600 blocks per 20 × 20 km window gross). Rationale:
  - Delta fields are small and fragmented (commonly around or below a
    feddan, 0.42 ha), so individual-field analysis from 50 m GCOV pixels
    would be dominated by mixed pixels and boundary error; a 500 m block
    aggregates many fields into a stable statistical unit while retaining
    real spatial replication.
  - 500 m is an integer multiple of both the 50 m analysis grid of v1 and
    the optical 50 m grid, so radar and optical summaries are computed on
    *identical* pixels (Analysis Plan v2, common-support rule).
  - A 500 m block mean over 50 m cells (100 cells) suppresses speckle far
    more than the v1 whole-window median while keeping block count high.
  - It is fine enough that crop composition varies meaningfully between
    blocks (needed for Section 4.5 adjustment) — at 2 km (the v1 NDVI
    summary scale) composition is nearly uniform within a site and the
    adjustment collapses.
- **Sensitivity block sizes (pre-specified, all reported):** 250 m, 1 km,
  2 km. v1 showed the regional correlation moving from 0.667 (2 km summary)
  to 0.571 at 1 km and 4 km summaries; v2 must show whether the *panel*
  estimand is stable across scales, not select the most favourable scale.
- **Field-level analysis:** where a defensible field-boundary layer is
  available (the crop-boundary source is an open item in Analysis Plan v2),
  repeat the primary analysis with fields as units as a sensitivity
  analysis. Blocks remain primary because they exist identically at all
  sites; fields do not.
- **Block eligibility (fixed in advance):** a block enters the panel for a
  site-season if, on the common valid-pixel mask, ≥ 50% of its area is
  cropland (ESA WorldCover cropland, refined by the crop map of
  Section 4.5) and ≥ 80% of its pixels are valid on ≥ 80% of matched
  dates. Water, aquaculture and urban blocks are *excluded from the crop
  panel* but retained in a separate, pre-specified "non-crop control
  panel" (Section 5.4, test D5) — they are evidence, not waste.
- Expected yield: of 400 gross blocks/site, of order 200–320 eligible crop
  blocks at inland sites and fewer (of order 120–200) at S2 — to be
  replaced by actual counts at freeze time. Across 5 sites: roughly
  1,000–1,400 crop blocks.

### 3.2 Temporal unit and series construction

- One observation per block per matched date. Matching follows v1 rules
  (nearest unused optical scene within ±4 days, quality-only selection),
  now with Landsat 8/9 **and** Sentinel-2 as optical sources; the
  Landsat-only match is retained as a sensitivity analysis for v1
  continuity.
- Seasons analysed separately (winter 2025/26, summer 2026); no pooling
  across the harvest gap. Expected matched dates per site-season: 12–18
  (NISAR 12-day cadence is the binding constraint; optical is denser).
- Per block-date, on the identical common mask: median γ0 HH and HV
  (linear and dB), median NDVI, the Section 5 indices, valid-pixel
  fraction, and the confounder values of Section 4.5. Block medians (not
  means) are primary for backscatter, matching v1's regional median and
  limiting speckle/outlier leverage; means are a sensitivity analysis.
- A block-date is missing (not imputed) when its valid fraction fails the
  eligibility rule; the panel is unbalanced by design and the estimators
  below handle that. Missingness is tabulated by site, date and reason.

### 3.3 Estimands (pre-specified, in priority order)

- **E1 — Within-block temporal association (PRIMARY, confirmatory).**
  The association between a block's backscatter anomaly and its own NDVI
  anomaly, anomalies taken against the block's site-season mean. This is
  the estimand v1 could not compute (it had one series per site) and the
  one that is immune to "all seasonal curves correlate" criticism at the
  *spatial* level: identification comes from blocks greening earlier/later
  and more/less than their neighbours.
- **E2 — Regional seasonal association (v1 replication, descriptive).**
  Site-median series per date, Spearman ρ per site-season, exactly as v1.
  Reported for continuity; never the headline claim, because n = number
  of dates only.
- **E3 — Between-block spatial association per phenological stage.**
  Across blocks within a site-stage, does the block with higher NDVI have
  higher backscatter? Complements E1 (space-for-space vs time-for-time).
- **E4 — First-difference association.** Block-level Δbackscatter vs
  ΔNDVI between consecutive matched dates (the panel version of v1's
  0.857 rate correlation), robust to any smooth shared seasonal trend.

---

## 4. Statistical analysis

### 4.1 Mixed-effects specification (primary model)

Fit separately per season, on the crop panel, with NDVI as outcome
(the backscatter-as-outcome mirror model is a pre-specified sensitivity
analysis, reported in the supplement):

```
NDVI_bt = β0 + β1·HV_bt + β2·HH_bt + β3·SM_st + β4·P_st
          + Σ_c γ_c · CropShare_bc + Σ_c δ_c · (HV_bt × CropShare_bc)
          + u_site + u_block(site) + (HV slope)_site
          + ε_bt,   ε following AR(1) within block
```

where b = block, t = date, s = site; SM = soil moisture and P =
precipitation (site-date level, Section 4.5); CropShare_bc is the block's
fraction of crop class c (rice, maize, cotton, other summer / wheat,
berseem, beet, other winter) in that season. Fixed effects: β (pooled
within association), crop-share main effects and — scientifically central —
the **HV × crop-share interactions δ**, which test whether the
backscatter–greenness coupling is crop-specific (e.g. present in maize/
cotton, absent or reversed in rice), the panel-level version of the
Section 5 question. Random effects: intercept by site, intercept by block
nested in site, and a random HV slope by site (5 sites is the minimum at
which a random slope is estimable; if the fit is singular, the
pre-specified fallback is random intercepts only with site fixed effects,
reported as such). Estimation: REML (e.g. `lme4`/`nlme` with an AR(1)
correlation structure, or equivalent); standard errors cluster-robust at
block level in addition to model-based errors.

Companion rank-based estimator (for continuity with v1's Spearman
framing): per-block Spearman ρ_b between HV (and HH) and NDVI across the
block's dates; the site-season summary is the median ρ_b with a bootstrap
interval (Section 4.2), and the pooled summary is a random-effects
meta-analytic mean of Fisher-z(ρ_b) across blocks. Blocks with < 8 valid
dates are excluded from ρ_b (pre-specified) but retained in the mixed
model. E4 is estimated analogously on first differences.

### 4.2 Spatial block bootstrap

- Resample **contiguous super-blocks**, not individual blocks: within each
  site, group the 500 m blocks into 2 × 2 km super-blocks (4 × 4 blocks,
  matching v1's largest sensitivity scale) and resample super-blocks with
  replacement within site, carrying each block's *entire time series*
  with it. This preserves both spatial dependence within 2 km and the
  full temporal dependence within a block.
- 2,000 replicates (v1 used 2,000 for its spatial bootstrap; same seed
  discipline — seed recorded in the frozen plan).
- Intervals: percentile 95% for ρ summaries and for the mixed-model
  fixed effects (refit per replicate; if refit failures exceed 5% of
  replicates, fall back to bootstrapping the rank-based estimator only
  and say so).
- Sensitivity: super-block sizes 1 km and 4 km, all reported.

### 4.3 Temporal autocorrelation

- Phenological series are smooth, so consecutive residuals within a block
  are positively autocorrelated; ignoring this was defensible in v1 only
  because v1 reported no p-values. In v2:
  - the primary model carries an AR(1) residual structure within block
    (AR(2) checked as sensitivity; chosen by pre-specified rule: use AR(2)
    only if it improves AIC by > 10 in a majority of site-seasons);
  - rank-based summaries use **circular block bootstrap over time within
    block** (block length 3 dates) when a temporal interval is needed, in
    addition to the spatial bootstrap of Section 4.2 (two-way resampling:
    super-blocks for space, moving blocks for time, combined in one
    scheme);
  - lag search is prohibited (Analysis Plan v2): all matches are
    contemporaneous (±4-day matching window); a single pre-specified
    ±1-step lag sensitivity is allowed and labelled as such;
  - first-difference estimand E4 is reported alongside levels, because
    differencing removes most of the shared smooth trend that inflates
    levels correlations.

### 4.4 Effective sample size (ESS) — reported for every estimand

Raw block-date counts must never be presented as sample sizes. Report,
per site-season and pooled:

- n_dates, n_blocks, n_block-dates (raw);
- **Temporal ESS per block:** T_eff = T·(1−ρ̂₁)/(1+ρ̂₁) under the fitted
  AR(1) coefficient ρ̂₁ of block residuals. Worked magnitudes (design
  stage): at T = 15 dates, ρ₁ = 0.3/0.5/0.7 gives T_eff ≈ 8.1 / 5.0 / 2.6
  — i.e. a season of NISAR dates is worth roughly 3–8 independent
  observations per block, not 15.
- **Spatial ESS:** design effect from the super-block structure,
  DEFF ≈ 1 + (m−1)·ICC with m = 16 blocks per 2 km super-block and ICC
  estimated from block-mean residuals; equivalently report
  n_blocks_eff = n_blocks / DEFF. With ICC in the plausible 0.1–0.3
  range, DEFF ≈ 2.5–5.5, so ~250 blocks/site behave like ~45–100
  independent spatial units.
- **Panel ESS for E1:** n_blocks_eff × T_eff, stated as the effective
  number of independent block-date contrasts, and used in all power
  language. E2's ESS is just the effective number of dates and will be
  printed next to every regional ρ to prevent over-reading.

### 4.5 Confounder adjustment strategy

Adjusted in the primary model (not by post-hoc variable selection):

1. **Soil moisture (SM).** Primary source: the NISAR Level-3 soil
   moisture product if the Validated release covers the site-seasons at
   freeze time; otherwise SMAP L3 (9 km) — in either case a *site-date*
   level covariate (one value per site-date, possibly a site median of
   the product's pixels), never a block-level one: pretending 9 km data
   resolve 500 m blocks would be a fabrication. ERA5-Land volumetric
   soil water (top layer) is the pre-specified sensitivity source.
   Adjustment enters as β3 above, plus a pre-specified HV × SM
   interaction check in the supplement. **Attenuation criterion
   (pre-specified):** if adding SM moves β1 (HV) toward zero by ≥ 50%
   and the SM term is itself significant, the manuscript must describe
   the HV seasonality as "substantially moisture-mediated"; if β1 moves
   < 20%, as "largely independent of the available moisture covariate,
   at its coarse resolution" — with the resolution caveat mandatory.
2. **Precipitation (P).** ERA5 daily precipitation aggregated to the
   inter-acquisition interval, site level. In the Delta, summer rainfall
   is minimal and irrigation dominates water input, so P is expected to
   matter mainly in winter; it is retained in both seasons for symmetry
   and because winter rain events are precisely when optical data gap
   out and radar must perform.
3. **Crop composition.** Block-level crop shares per season from the
   best available crop map (Sentinel-2-based classification produced by
   Workstream A/B or an existing published Delta crop map, with its
   accuracy stated; ESA WorldCover provides the static cropland mask
   only — it is not a crop map and must not be described as one).
   Governorate statistics [USDA-GAIN-2021] are used only as a plausibility
   check on map totals. Composition enters as main effects and as the
   HV × share interactions (Section 4.1); a stratified re-analysis
   (rice-dominant blocks ≥ 50% rice vs maize/cotton-dominant blocks vs
   mixed) is pre-specified as the readable companion to the interactions.
4. **Geometry and product artefacts.** Single primary track/geometry per
   site-season (Section 2.4); incidence-angle range per block recorded
   and included as a covariate if it varies materially within a window;
   only Validated GCOV used, granule IDs logged (Analysis Plan v2).
5. **What is deliberately not adjusted for:** NDVI-derived quantities on
   the right-hand side (no EVI/LAI covariates — circular), and any
   variable selected because it improves the correlation.

### 4.6 Power considerations

For a single correlation of independent pairs (two-sided α = 0.05,
power = 0.80, Fisher-z), the required n is:

| True ρ | 0.30 | 0.40 | 0.50 | 0.60 | 0.70 |
|---|---|---|---|---|---|
| Independent pairs needed | 85 | 47 | 30 | 20 | 14 |

Read against the design:

- **E2 (regional, per site-season)** has n ≈ 12–18 dates → powered only
  for ρ ≳ 0.65, and after temporal ESS correction (T_eff ≈ 3–8) for
  almost nothing. This is exactly v1's situation (ρ = 0.667 at n = 8)
  and is why E2 is descriptive. Pooling E2 across 5 sites × 2 seasons
  (10 series) in a random-effects meta-analysis of Fisher-z values
  recovers a meaningful *average* regional association with an honest
  heterogeneity estimate — that pooled E2 is reportable, individual
  site-season ρ values are exploratory.
- **E1 (primary panel)** is where the power is. Design-stage arithmetic:
  ~1,000–1,400 blocks × 12–18 dates ≈ 15,000–22,000 raw block-dates.
  Applying the Section 4.4 design effects jointly (spatial DEFF 2.5–5.5,
  temporal T/T_eff ≈ 2–6, combined conservatively ≈ 10–25), the panel
  ESS is of order **800–2,000 effective contrasts** — an order of
  magnitude above the 85 needed for ρ = 0.30, and comfortably above the
  30 needed for ρ = 0.50. The design is therefore powered for the
  scientifically interesting range ρ ≈ 0.3–0.7 for E1 and E4, *provided*
  blocks are retained at scale — which is why block eligibility rules
  must not be tightened after seeing results.
- **Interactions (δ, crop-specific coupling)** are the least powered
  element: detecting a difference of Δρ ≈ 0.3 between crop strata needs
  roughly 4× the per-stratum n of a single-ρ test. With rice-dominant
  and maize/cotton-dominant strata each expected to hold several hundred
  blocks, the interaction test is adequately powered for large
  differences (the v1 RVI result, if real, is a large difference) and
  underpowered for subtle ones; null interaction results will be
  reported with their intervals, not as "no difference".
- **Site-level contrasts** (5 sites) are never powered for formal
  testing and are pre-designated descriptive/stratified. No p-values
  will be attached to site rankings.
- Before freezing, these analytic approximations are to be replaced by a
  **simulation-based power check**: simulate panels under the fitted v1
  magnitudes with AR(1) ρ₁ ∈ {0.3, 0.5, 0.7}, spatial ICC ∈ {0.1, 0.2,
  0.3}, and the actual eligible-block counts; report simulated power for
  E1 at ρ = 0.3/0.5 in the supplement. If simulated power for ρ = 0.3
  falls below 0.8, the pre-specified remedy is adding the descending
  geometry as additional dates (with a geometry fixed effect), not
  loosening eligibility or changing the estimand.

### 4.7 Sentinel-1 benchmark design (added-value test)

Same pipeline, same blocks, same dates, different sensor — the benchmark
is a *paired* comparison, not a second study:

- **Data:** Sentinel-1 RTC γ0 VV and VH (the C-band analogues of HH and
  HV), processed to the same 50 m grid, aggregated to the same blocks on
  the same common mask. One primary geometry per site (matching the
  NISAR primary geometry direction where possible); Sentinel-1 dates
  matched to the same optical dates under the same ±4-day rule
  (Sentinel-1's denser archive means it will rarely be the binding
  constraint; where both sensors have several candidates, take each
  sensor's nearest — selection by date/quality only).
- **Comparisons (all paired by block-date, all with Section 4.2
  bootstrap intervals on the *difference*):**
  1. ρ_b distributions: NISAR HV–NDVI vs Sentinel-1 VH–NDVI per block;
     primary benchmark statistic = median paired difference in
     Fisher-z(ρ_b).
  2. Predictive added value: leave-one-date-out and leave-one-site-out
     cross-validated R² for NDVI from (a) Sentinel-1 alone, (b) NISAR
     alone, (c) both. Claim "added value" only if (c) − (a) > 0 with a
     bootstrap interval excluding 0 in the pooled analysis.
  3. RVI-analogue behaviour: C-band RVI (4·VH/(VV+VH)) vs L-band RVI
     trajectories per crop stratum — C-band interacts with leaves/small
     structure, L-band penetrates to stems/soil, so *divergent* RVI
     behaviour between bands is itself mechanistic evidence
     (Section 5).
  4. Gap performance: association strength computed only on dates where
     optical data exist is common to both; additionally report each
     radar's temporal coverage completeness (fraction of the season's
     12-day slots filled) — NISAR's systematic plan vs Sentinel-1's
     actual archive over Egypt in 2025/26–2026.
- **Fairness rules:** identical masking, identical block eligibility,
  identical estimators; no per-sensor tuning of thresholds; speckle
  handling differs only where the products themselves differ (documented).
  A result of "no added value over Sentinel-1 for this estimand" is a
  reportable, pre-accepted outcome.

---

## 5. The RVI investigation (scattering-mechanism discrimination)

### 5.1 The anomaly to explain

In v1, over the 8 matched dates at S0: HV–NDVI ρ = +0.667 and HH–NDVI
ρ = +0.762, but the dual-pol radar vegetation index
RVI = 4·HV/(HH+HV) (linear γ0) correlates with NDVI at **ρ = −0.976**:
mid-season, HH rose by ≈ +4.2 dB while HV rose by ≈ +3.0 dB, so the
cross-pol *share* of total power fell as greenness peaked. A naive
volume-scattering story predicts the opposite (growing canopy →
more depolarised volume return → HV share and RVI rise). v2 treats
explaining this as a first-class research question (Analysis Plan v2,
Q3), with the discriminating tests specified *here, in advance*.

### 5.2 Quantities computable from dual-pol HH/HV (and only those)

From GCOV HH and HV γ0 (linear power) per block-date, compute:

| Quantity | Definition | Reads as |
|---|---|---|
| γ0_HH, γ0_HV | as delivered (dB and linear) | co-pol (surface/double-bounce sensitive) vs cross-pol (volume sensitive) power |
| Span | HH + HV (linear) | total dual-pol power |
| Cross-pol ratio | HV/HH (linear); HV − HH (dB) | depolarisation share; falls in v1 mid-season |
| Co-pol dominance | HH − HV (dB) | inverse of the above, reported for readability |
| RVI (v1 definition) | 4·HV/(HH+HV) | bounded transform of HV/HH; monotone in it — **not independent evidence** |
| DpRVI | dual-pol RVI from the 2×2 covariance matrix eigenvalues (Mandal et al. formulation), where GCOV covariance terms are available | degree-of-polarisation-based vegetation index; check availability at freeze time — if only intensities are usable, DpRVI is dropped and the drop is logged |
| Dual-pol scattering powers (exploratory) | surface-like, dihedral-like and unpolarised power fractions from the HH–HV dual-pol decomposition of Nihar et al. (IEEE JSTARS 2026, simulated NISAR) | approximate mechanism fractions from dual-pol data |

**Explicitly not available from HH/HV dual-pol data, and not to be
claimed:** a true Freeman–Durden three-component decomposition and
Cloude–Pottier entropy/anisotropy/α, both of which require quad-pol
(including VV, VH and their cross-correlations). Where the manuscript
uses Freeman–Durden *language* (surface / double-bounce / volume), it
refers to the physical mechanisms and to dual-pol proxies for them,
never to a Freeman–Durden decomposition having been run on these data.
If quad-pol NISAR acquisitions exist over any site-season, a genuine
decomposition on that subset is a welcome *validation extra*, not part
of the confirmatory design.

Water-cloud model (WCM) fits, per crop stratum:
γ0 = γ0_veg·(1 − τ²) + τ²·γ0_soil, with τ² = exp(−2·B·VWC/cos θ),
VWC proxied by NDVI, fitted separately for HH and HV. The WCM is the
quantitative arena in which the two explanations compete: a
volume-dominated signal loads onto the vegetation term with weak soil
sensitivity; a surface/double-bounce-dominated signal loads onto the
soil term and its moisture dependence.

### 5.3 Competing explanations and their predicted patterns

**H-VOL (volume scattering dominates the seasonal signal).** Predicts:
HV rising proportionally *faster* than HH into peak season (HV/HH and
RVI ↑ with NDVI); HV–NDVI the strongest association; the association
survives soil-moisture adjustment (Section 4.5 criterion: β_HV moves
< 20%); effect strongest in tall, dense, non-flooded canopies
(maize/cotton blocks, site S4) and weakest over open water/bare soil;
WCM vegetation term dominant for HV; Sentinel-1 VH shows the same sign
of RVI behaviour (both bands see canopy volume, C-band more so).

**H-SURF (surface / soil-moisture scattering dominates).** Predicts:
HH rising faster than HV (HV/HH and RVI ↓ as in v1); HH tracking the
soil-moisture covariate and irrigation timing more closely than NDVI;
β_HH attenuating ≥ 50% when SM enters the model; the pattern strongest
in low-lying, fine-textured, frequently irrigated blocks and after
irrigation/rain events (event-level check: HH jumps within one
acquisition of a known water-input event at constant NDVI); WCM soil
term dominant for HH.

**H-DB (double-bounce dominates, specifically in flooded rice).**
Predicts: an HH *excess* localised in rice-dominant blocks and in the
phenological window where standing water coexists with emerged stems
(stem–water dihedral), i.e. HH/HV peaking after transplanting/flooding
and *before* peak NDVI (a lead of HH over NDVI in rice blocks only);
the RVI–NDVI negative association strong in rice strata (S0, S1, S2)
and weak/absent in the no-rice control S4 and in maize/cotton strata;
Sentinel-1 VV showing a parallel but not identical pattern (C-band
double-bounce is attenuated by the canopy earlier than L-band).
H-DB and H-SURF are siblings — both are "HH-led" — and are separated
by the *spatial* test (rice blocks only vs all wet blocks) and the
*timing* test (HH excess tied to the flooding calendar vs tied to
measured moisture), not by the sign of RVI alone.

### 5.4 Pre-specified discriminating tests

- **D1 — Ratio trajectories by stratum.** HV−HH (dB) and RVI per
  site-season × crop stratum (rice-dominant / maize-cotton-dominant /
  mixed / winter wheat / winter berseem), plotted against NDVI stage.
  H-VOL requires RVI ↑ with NDVI in non-rice strata; v1's pattern
  replicated *only* in rice strata supports H-DB; replicated
  everywhere supports H-SURF (or a general HH-led mechanism) and
  refutes a paddy-specific story.
- **D2 — Moisture attenuation.** Section 4.5 criterion applied
  separately to β_HH and β_HV, per stratum where SM resolution allows
  (site level).
- **D3 — Flooding-window lead/lag.** In rice-dominant blocks, cross-
  correlate HH excess (HH residual after the pooled NDVI model) with
  the rice flooding calendar windows of Section 2.2 at the single
  pre-specified lag of one acquisition (no lag search). An HH excess
  concentrated in the flooding window supports H-DB.
- **D4 — Band comparison.** L-band vs C-band RVI trajectories per
  stratum (Section 4.7.3). Convergent behaviour weakens any
  L-band-specific penetration/double-bounce narrative; divergence in
  rice (L-band HH excess > C-band) supports it.
- **D5 — Non-crop control panel.** Open-water/aquaculture blocks
  (mainly S2) and urban blocks: RVI there should be flat/noise with no
  NDVI coupling. If the "vegetation" indices move seasonally over open
  water, a processing or moisture artefact is implicated and all
  mechanism claims are suspended until it is explained.
- **D6 — WCM term shares.** Per stratum and polarisation, report the
  fitted vegetation vs soil term contributions at peak season with
  bootstrap intervals. Mechanism language in the manuscript must match
  the dominant fitted term, per stratum — a single Delta-wide mechanism
  claim is prohibited unless D1–D6 genuinely converge on one.

### 5.5 Decision table (binding on the discussion section)

| Observed combination | Manuscript conclusion |
|---|---|
| RVI ↓ only in rice strata; HH excess in flooding window (D3); SM attenuation partial | Double-bounce/surface contribution in flooded rice superimposed on a volume signal elsewhere — the v1 anomaly is a rice-water phenomenon |
| RVI ↓ in all strata incl. S4; β_HH attenuates ≥ 50% with SM (D2); WCM soil term dominant | The seasonal backscatter signal at L-band over the Delta is substantially soil-moisture/irrigation-driven; NDVI agreement is partly a shared-seasonality artefact — report as such |
| RVI ↑ in non-rice strata, ↓ only in rice; β_HV robust to SM | Volume scattering confirmed for dryland crops; rice is the exception requiring the H-DB account — the strongest, most publishable outcome |
| D5 controls fail | No mechanism claims; paper reframed as methods/artefact report until resolved |

---

## 6. Risks and honest limitations of this design

- Five sites in one Delta cannot support global claims about NISAR
  agriculture performance; the manuscript's scope is the irrigated Nile
  Delta, stated as such.
- Soil-moisture covariates are coarse (site level); D2 can detect large
  moisture mediation, not subtle mediation. This bounds, and must be
  stated as bounding, the H-SURF test.
- Crop shares are only as good as the crop map; misclassification
  attenuates interactions toward zero, so null δ results are weak
  evidence (Section 4.6).
- Winter 2025/26 NISAR coverage depends on the mission's early
  operations/Validated reprocessing; if winter coverage fails the
  Section 2.4 check at a site, that site-season is dropped pre-freeze,
  not replaced post-hoc.
- Berseem's repeated cutting (every 30–35 days [GYGA-Egypt]) creates
  high-frequency NDVI saw-tooth that 12-day sampling aliases; winter
  berseem strata are analysed with this stated caveat, and E4
  (first differences) is the preferred estimand there.

## References (sources cited above)

- [USDA-GAIN-2021] USDA Foreign Agricultural Service, GAIN Report:
  *Egyptian Parliament Approves the Prohibition of Rice Cultivation in
  Non-Designated Areas*, Cairo, 25 May 2021 (MWRI Decree 305/2020 rice
  governorates and 2021 early-maturing variety allotments by
  governorate). https://apps.fas.usda.gov/newgainapi/api/Report/DownloadReportByFileName?fileName=Egyptian%20Parliament%20Approves%20the%20Prohibition%20of%20Rice%20Cultivation%20in%20Non-Designated%20Areas%20_Cairo_Egypt_05-25-2021
- [USDA-Sugar-2001] USDA Foreign Agricultural Service, GAIN Report
  EG1010, *Egypt: Sugar Annual*, 11 Apr 2001 (cane primarily in Upper
  Egypt; beet in the northern Delta incl. Kafr El Sheikh and the Belqas
  factory in Dakahlia). https://apps.fas.usda.gov/newgainapi/api/Report/DownloadReportByFileName?fileName=Sugar+Annual_Cairo_Egypt_04-11-2001.pdf
- [IRRI-RIICE-2022] IRRI / Tanta University / ESA, *Mapping of Rice
  Areas in Egypt using SAR Imagery* (RIICE), Dec 2022 (Delta rice
  concentration, six production governorates, northern-strip salinity,
  Dakahlia ranking). https://zenodo.org/record/7539805/files/Mapping_of_Rice_Areas_in_Egypt_using_SAR_Imagery.pdf?download=1
- [FAO-Rice-Egypt] FAO Rice Information, *Egypt* country profile
  (producing zones incl. Damietta, Dakahlia, Kafr El Sheikh, Sharkia,
  Beheira, Gharbia; rice season and irrigated practice).
  https://www.fao.org/4/y4347e/y4347e0o.htm
- [GYGA-Egypt] Global Yield Gap Atlas, *Egypt* (Nile Delta sowing and
  harvest windows for wheat, rice, maize, cotton, berseem, sugar beet).
  https://yieldgap-test.containers.wur.nl/egypt
- [BRICS-Egypt] ICAR / BRICS Agricultural Research Platform, *Arab
  Republic of Egypt* country report (three-season system: winter
  Nov–Apr wheat/berseem; summer May–Oct rice/maize/cotton; Delta old
  lands). https://icar.org.in/sites/default/files/Circulars/Egypt_BRICS_Agriculture_Report.pdf
- [SciRep-KES-2025] *Assessment of land use/land cover changes for Kafr
  El-Sheikh governorate, Egypt, utilizing remote sensing*, Scientific
  Reports (2025) (governorate rice contribution, first in sugar beet,
  second in cotton; Lake Burullus). https://www.nature.com/articles/s41598-025-96601-7
- [WAS-KES] El-Gamal, *Aquaculture Development at Kafr El Sheikh Case
  Study*, World Aquaculture Society meeting abstract (governorate
  aquaculture extent, Lake Burullus, rice–fish culture).
  https://www.was.org/MeetingAbstracts/ShowAbstract/47208
- [NISAR-ObsPlan] Rosen et al., *NISAR Science and Applications
  Overview*, ISPRS IPAC 2018 (12-day repeat, ascending + descending,
  >240 km swath, incidence 33–47°, Background Land dual-pol HH/HV).
  https://www.isprs.org/proceedings/2018/2018-Dehradun-IPAC-Session/A3_RK-ISPRS-NISAR.pdf
- [NISAR-AMS] NASA/JPL, *The NASA-ISRO SAR Mission* (AMS 2016 abstract:
  systematic coverage of all land and ice on ascending and descending
  passes every 12 days). https://ams.confex.com/ams/96Annual/webprogram/Paper290323.html
- Nihar, A. et al., *Crop Classification Using Dual-Pol Scattering
  Powers From Simulated NISAR L-Band SAR Data*, IEEE Journal of Selected
  Topics in Applied Earth Observations and Remote Sensing, vol. 19
  (2026) — dual-pol (HH–HV) scattering-power decomposition used in
  Section 5.2. https://iris.uniroma1.it/retrieve/695f4c8d-f66b-4063-8578-0fcf6cf20464/Nihar_Crop-classification-using_2026.pdf
- Mandal, D. et al., dual-pol radar vegetation index (DpRVI)
  formulation from the 2×2 dual-pol covariance matrix — as reviewed in
  Section 5.2; availability from GCOV to be confirmed at freeze time.
