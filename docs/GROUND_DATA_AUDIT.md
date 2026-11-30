# Ground / Reference Data Audit — Undula NISAR Paper (Workstream F)

**Purpose:** fix the "no ground data" ceiling identified in `docs/LITERATURE.md` §5
(reviewer attack #5) by auditing *existing, obtainable* field/reference datasets for
Nile Delta agriculture. Audit date: 30 November 2026. Companion to
`docs/SITES_AND_DESIGN.md` (sites S0–S4 + reserve S5) and `docs/ANALYSIS_PLAN_V2.md`.

**Verification rule (same as LITERATURE.md):** every link/DOI below was seen on a
publisher page, repository record, or official programme page during this audit.
Where a fact could **not** be verified that way, it is explicitly flagged
**[not verified]** rather than asserted. Negative findings ("not public", "no station
found") are reported as findings, with the search route stated.

**Sites referenced throughout** (from SITES_AND_DESIGN.md): S0 Kafr El Sheikh
31.10 N, 30.95 E · S1 Mansoura–Belqas, Dakahlia 31.08 N, 31.42 E · S2 Kafr
Saad–Faraskur, Damietta 31.28 N, 31.70 E · S3 Damanhur–Nubaria fringe, Beheira
30.95 N, 30.42 E · S4 Shibin El Kom–Quesna, Menoufia 30.62 N, 30.95 E · S5 (reserve)
Zagazig–Husseiniya, Sharqia 30.68 N, 31.55 E. Analysis season: **summer 2026**
(May–Oct; NISAR Provisional GCOV). Winter arm was dropped from v2 (see
ANALYSIS_PLAN_V2 amendment), so winter reference data matter only as context.

**Headline conclusion (read this first):** No public dataset provides field-level
ground truth *for summer 2026* — none can, because the season's field campaigns, if
any, are not yet published, and official summer-2026 statistics will not exist until
late 2027 (§6). What *is* obtainable now is a three-layer substitute that, used
honestly, answers most of the reviewer attack:

1. **Spatial stratification layers (downloadable today, open licence):** FAO WaPOR
   Phase 2 Egypt crop-type maps 2023–24 (one site, Sidi Ghazi, sits in Kafr El
   Sheikh governorate in the same plain as S0), the 20 m Africa Rice Map 2023, and
   ESA WorldCereal 2021 — these supply block-level crop shares for the §4.5
   confounder adjustment and the rice/non-rice strata of tests D1/D3.
2. **Phenology-timing reference (published, citable):** the Cyran et al. 2025
   reference crop calendar for El Gharbia (maize/rice/wheat/clover planting and
   harvest dates, ±15-day evaluation tolerance), the GYGA Egypt calendars already in
   SITES_AND_DESIGN §2.2, and Sakha station trial records (§7) — these anchor the
   flooding-window test D3 and stage definitions without any new fieldwork.
3. **Collaboration asks (weeks–months, uncertain):** the Maze et al. 2025 field
   samples (ARC/CLAC) and the Cyran/Tanta parcel polygons are both "on request"
   class assets. A data-sharing request to ARC/CLAC and to Tanta University is the
   only route to genuine field polygons; even if granted, they cover 2021/2023
   (Maze) and 2017–2022 (Cyran), so they validate *method and strata*, not the
   2026 season itself.

The manuscript must therefore keep the LITERATURE.md discipline — NDVI is a
*comparator*, crop maps are *stratification*, calendars are *timing reference* —
and must not upgrade any of these layers into "validation against ground truth
for 2026". What the layers *do* buy: the crop-share covariates the design already
requires, an independent rice mask for the H-DB test, published phenology anchors,
and a defensible "reference-data triangulation" paragraph that materially weakens
reviewer attack #5.

---

## 1. Maze et al. 2025 — ~11,000 Delta field samples (ISPRS Journal)

**What it is.** Maze, M., Attaher, S., Elsawy, R., Taqi, M.O., Moussa, A.S., et al.
(2025), *Enhanced agricultural land use/land cover classification in the Nile Delta
using Sentinel-1 and Sentinel-2 data and machine learning*, ISPRS J. Photogramm.
Remote Sens. 229, 239–253. DOI: 10.1016/j.isprsjprs.2025.08.019 (verified in
LITERATURE.md §3.1). Authors are at the Central Laboratory for Agricultural Climate
(CLAC), Agricultural Research Center (ARC), Giza. The study trained/validated
Sentinel-1+2 ML classifiers (XGBoost best) on **~11,000 field samples** collected in
the **2021 and 2023 summer seasons**, focused on maize and rice (≈70% of Delta
summer cropping). OA 94.3% (2021) → 74% on independent 2023 data.

**Is the dataset public? — No public copy found.** This audit searched for a
repository deposit (Zenodo/Mendeley Data/GitHub/journal supplementary) linked to
the paper and found **none**. The article's own data-availability statement could
not be retrieved during this audit (publisher page fetch failed), so the formal
statement is **[not verified]**; but no indexed public deposit exists, which is
the operative fact. (Caution: a Feb 2025 Preprints.org paper by the same group is
a *different, earlier* study — east Delta, 11,637 Google-Earth-labelled polygons,
6 LULC classes — and must not be conflated with the ISPRS field-sample dataset.)

**Coverage vs our sites/season.** Delta-wide sampling for summer maize/rice in
2021 + 2023 — spatially the best-matched field dataset in existence for S0–S3,
but temporally it brackets, and does not include, summer 2026.

**Access route + cost/effort.** Direct request to the ARC/CLAC authors
(corresponding author at CLAC, ARC Giza). Cost: zero monetary; effort: one
well-argued email + likely an institutional data-sharing agreement; timeline
weeks–months, outcome uncertain. Egyptian ARC groups have shared data within
national collaborations before; an Egyptian-affiliated corresponding author
(Mohamed) materially improves the odds — flag for the authorship plan.

**Licence.** None published (no deposit) — any use would be under the terms of
the sharing agreement.

**Claim it can support.** *Stratification / method validation* (not 2026
validation): if obtained, the samples let us (a) train/validate our own
Sentinel-2 crop-share classification for §4.5 with real field labels instead of
relying solely on published maps, and (b) sanity-check block crop shares at
S0–S3. Even *without* the samples, the paper's published cross-year result
(94.3% → 74%) is citable justification for our multi-season caution.

**Verdict:** highest-value collaboration ask; not a download. Do not block the
pipeline on it.

---

## 2. Cyran et al. 2025 — 42 fields × 6 years, El Gharbia (JAG)

**What it is.** Cyran, K., et al. (2025), *Retrieving crop phenology at field-scale
in the Nile Delta based on Sen2Like and PlanetScope data*, Int. J. Appl. Earth
Obs. Geoinf. 142, 104716. DOI: 10.1016/j.jag.2025.104716 (verified; full text read
during the literature audit). Ground data were provided by **Tanta University**
(Faculty of Agriculture; co-author El Baroudy): **~70 parcel polygons, 42 selected
fields**, over **~50 km² NE of Tanta, El Gharbia governorate**, with a crop
sequence recorded per parcel per season for **2017–2022** (415 registered seasons:
maize 126, clover 114, wheat 90, rice 85).

**Published reference calendar (Table 3 of the paper — directly reusable):**
maize plant 01-May / harvest 10-Aug · rice plant 15-May / harvest 10-Oct ·
wheat plant 10-Nov / harvest 01-May · clover plant 01-Oct / harvest 01-May.
Phenology metrics were evaluated against this calendar with a ±15-day tolerance;
91% of seasons detected (Sen2Like) vs 88% (Sentinel-2 alone).

**Coverage vs our sites/season.** The field cluster is in El Gharbia, **adjacent
to — not inside — S0/S1** (it lies between them, south of S0 and west of S1).
Seasons end in 2022. So: no direct spatial overlap with any analysis window, and
no 2026 data. Its value is the *calendar and the parcel-crop-sequence concept*,
both transferable across the central Delta.

**Access route + cost/effort.** The paper's data-availability statement reads
verbatim: **"Data will be made available on request."** Route: email the
corresponding author / Tanta University co-author requesting the parcel polygons
+ crop sequences. Cost: zero monetary; effort low–moderate; timeline uncertain.

**Licence.** None stated publicly; use under whatever terms the authors set.

**Claim it can support.** *Phenology timing* (primary): the Table 3 calendar is a
published, Delta-specific, field-derived anchor for (a) defining the rice
flooding window in test D3 (planting 15-May ⇒ flooding/transplant stage precedes
and overlaps our June season start — quantifies the left-censoring already noted
in SITES_AND_DESIGN §2.2), (b) stage boundaries for E3, and (c) the ±15-day
tolerance as a defensible uncertainty on stage timing. If the polygons are
obtained: *stratification* cross-check for central-Delta crop sequences.

**Verdict:** cite the calendar now (zero cost); send the polygon request in the
same batch as the Maze request.

---

## 3. ESA WorldCereal — 2021 products, RDM, and Phase II

**What it is.** ESA WorldCereal v100: global 10 m products **for 2021 only** —
temporary crops, active cropland, maize, winter cereals, spring cereals,
irrigation (plus confidence layers), produced per agro-ecological zone (AEZ).
Methods: Van Tricht et al. 2023, ESSD, DOI: 10.5194/essd-15-5491-2023. A new
global batch was promised for end of 2026 **[status at audit date: not yet
released — re-check before submission]**; Phase II additionally offers *custom*
crop mapping over a user AOI via the openEO/Copernicus Data Space Processing Hub
(i.e., we could run the WorldCereal system on summer 2026 ourselves — a
processing route, not a reference dataset).

**Egypt accuracy.** No Egypt-specific accuracy figure was retrieved; published
accuracies are global/AEZ-level (Africa is the weakest continent in the product
validation, per the ESSD paper). Treat Egypt pixel quality as **unquantified**
and say so if used.

**Coverage vs our sites/season.** All five sites are covered spatially (global
product), but the reference year is **2021**, five seasons before the analysis
season, and there is **no rice product** — the single most important class for
our design is absent. Maize and cereals layers are usable; rice must come from
§4/§5 sources.

**Access route + cost/effort.** Free download: Zenodo DOI 10.5281/zenodo.7875104
(full archive 236.9 GB; per-product/per-AEZ ZIPs are the practical route), Google
Earth Engine asset `ESA/WorldCereal/2021/MODELS/v100`, or the web viewer's AOI
download. Effort: hours. **Licence: CC BY 4.0.**

**Reference Data Module (RDM) — checked directly.** The RDM distributes
harmonised in-situ reference datasets via https://rdm.esa-worldcereal.org/ and
Zenodo. This audit downloaded the Oct 2025 RDM release (Zenodo record 17288873)
Africa archives for 2021, 2023, 2024 and 2025 and listed their contents:
**none contains an Egypt dataset** (the 2021 Africa archive's 19 datasets cover
e.g. Ethiopia, Kenya, Uganda, Tanzania, Mozambique, South Africa; 2023–2025
Africa archives contain Morocco only). Verified negative: the RDM is **not** a
source of Delta field parcels.

**Claim it can support.** *Stratification (weak, dated):* cropland extent and
maize/cereal shares as a cross-check on our primary crop-share source, with an
explicit 2021-vs-2026 land-use-change caveat (Delta rotations are stable in
extent but rotate crops annually — extent is reusable, crop identity is only a
prior). The Phase II custom-processing route is a legitimate way to produce a
*2026* WorldCereal-consistent classification, but its output is a model product,
not reference data.

**Verdict:** download the cropland/maize/cereals layers as a cross-check layer
only; do not use as the primary crop-share source; do not spend time on the RDM
for Egypt.

---

## 4. Rice-specific maps: IRRI/ESA RIICE (2022) and the Africa Rice Map 2023

### 4a. RIICE Egypt (Mathieu 2022)

**What it is.** IRRI / Tanta University / ESA RIICE technical report, *Mapping of
Rice Areas in Egypt using SAR Imagery* (Dec 2022), Zenodo record 7539805,
DOI: 10.5281/zenodo.7539805, CC BY. It produced a Sentinel-1-based **rice-area
map and start-of-season map for the Delta, summer 2022**.

**Access reality.** The Zenodo record contains **only the report PDF (1.5 MB)** —
the rice and start-of-season maps exist as figures/results *inside* the report;
**no raster is downloadable**. The underlying rasters would require a request to
IRRI / Tanta University.

**Coverage/claim.** Delta-wide, 2022 — spatially ideal, temporally adjacent.
As published (figures only) it supports *context and cross-checking of rice
extent magnitudes*, not block-level stratification. If rasters are obtained via
the Tanta connection (§2 request — same institution), it becomes a genuine
rice-stratification layer for 2022.

**Verdict:** cite as operational context (already in LITERATURE.md §3.4); fold
the raster request into the Tanta University ask; do not plan around receiving it.

### 4b. 20 m Africa Rice Distribution Map 2023 (Jiang et al. 2025) — the usable one

**What it is.** Jiang, J., et al. (2025), *The 20 m Africa rice distribution map
of 2023*, Earth Syst. Sci. Data 17, 1781–1805, DOI: 10.5194/essd-17-1781-2025.
Dataset: Zenodo DOI: 10.5281/zenodo.13729353, **open**, per-country GeoTIFFs
(Egypt = two tiles, ~28 MB + ~3 MB). Reported average classification accuracy
>85%, R² >0.9 against national statistics; Egypt paddy area in the product:
689,114 ha (2023).

**Coverage vs our sites/season.** Covers all Delta sites at 20 m for **2023** —
the most recent open rice mask available. Rice extent in the northern Delta is
administratively constrained (MWRI allotments, §6), so a 2023 mask is a strong
prior for 2026 rice *location*, though individual fields rotate.

**Access/licence.** Immediate free download from Zenodo; CC BY (journal/data
record). Effort: <1 hour including clipping to S0–S4.

**Claim it can support.** *Stratification (primary for rice):* block-level rice
share for the D1/D3 strata and the §4.5 crop-share covariate, jointly with §5 —
with the rotation caveat stated, and with sensitivity to mask vintage reported.
This is currently the best obtainable rice layer.

**Verdict:** **acquire now** (rank 1–2, §9).

---

## 5. FAO WaPOR Phase 2 — Egypt crop-type maps 2023–24 (incl. Sidi Ghazi, Kafr El Sheikh)

**What it is.** FAO, *New crop type mapping data for Egypt* (WaPOR Phase 2, with
Egypt's MWRI and MALR): Sentinel-2 crop-type classifications trained/validated on
**field data collected 15 May 2023 – 15 Oct 2024** (summers 2023 + 2024, winter
2023/24) for three irrigation areas: **Zankalon** (100,000 feddan ≈ 42,000 ha,
Sharqia), **Sidi Ghazi** (57,000 feddan ≈ 23,900 ha, **Kafr El Sheikh
governorate**), and **Mallawi** (27,000 feddan; Minya governorate — note: the FAO
page describes all three as "in the Nile Delta region", but Mallawi is in Middle
Egypt on the Nile Valley; treat that page wording as an error and use only
Zankalon/Sidi Ghazi for Delta purposes). Earlier WEPS-NENA crop maps for the
same three sites covered 2019–2020. WaPOR Level-3 layers are 20 m.

**Coverage vs our sites/season.** Sidi Ghazi is a markaz in Kafr El Sheikh
governorate in the same El Hamoul–Sidi Salem plain as **S0** — overlap with the
S0 window is plausible but **must be verified against the downloaded polygon
before any claim is made [verification step, §9]**. Zankalon (Sharqia) is the
relevant comparator for reserve site S5, not for S1–S4. Seasons 2023–24: the
most recent field-trained crop maps in existence for any part of our study area.

**Access route + cost/effort.** FAO Agro-informatics data portal dataset page
("New crop type mapping data for Egypt", posted 04/08/2026) links a share view
on the FAO data apps portal (data.apps.fao.org); WaPOR Level-3 products are
served via the WaPOR portal (wapor.apps.fao.org). Free; effort: hours
(navigation + clipping). **Licence:** FAO open-data terms via the portal —
**confirm the exact licence label on the download page at acquisition time**
[not pinned down in this audit].

**Claim it can support.** *Stratification (primary, where it overlaps):* the
only field-trained, multi-crop (not just rice) classification near any site —
block crop shares for §4.5 at S0 if the Sidi Ghazi polygon overlaps, including
non-rice classes (maize/cotton/clover) that §4b cannot provide. Also a
*methods cross-check*: an independent, field-trained 2023–24 classification to
compare our own 2026 Sentinel-2 classification against in overlapping classes.

**Verdict:** **acquire now** (rank 1, §9), with the S0-overlap verification as
the first processing step.

---

## 6. Official statistics — MALR / CAPMAS, USDA GAIN, FEWS NET

**What exists.** MALR is the source authority for crop area/production; CAPMAS
publishes the *Annual Bulletin of Statistical Crop Area and Plant Production*
(Arabic, annual): crop area + production by **governorate × season (summer /
winter / nili)**. USDA FAS GAIN reports (Cairo post) republish MALR/MWRI figures
in English, including the **MWRI rice allotments by governorate** (Ministerial
Decree 305/2020: nine designated rice governorates; 2021 early-maturing
allotments e.g. Kafr El Sheikh 79,716 ha, Dakahlia 76,671 ha, Sharqia 53,697 ha,
Beheira 44,793 ha, Damietta 17,640 ha — already used in SITES_AND_DESIGN).
GAIN EG2026-0002 (Grain and Feed Annual, 11 Mar 2026) gives the current-season
national outlook.

**Machine-readable route.** **FEWS NET Data Explorer** — Egypt crop dataset
(MALR/CAPMAS via IFPRI / HarvestStat MENA): administrative units down to
**markaz/district**, seasons winter/summer/nili. This is the practical way to
get governorate/markaz crop shares as a table without hand-digitising Arabic
PDF bulletins. (HarvestStat *Africa* proper covers sub-Saharan countries to
2022 and is not the Egypt route; the Egypt data book is the MENA branch —
help.fews.net, Egypt Data Book, updated Jan 2026.)

**The timing problem (critical, honest).** CAPMAS bulletins lag ~1 year: the
2024/2025 bulletin was released around Nov 2026. **Summer 2026 governorate
statistics therefore do not exist yet** and will not exist at submission time
(expected late 2027). Any 2026 "validation against official statistics" is
impossible by construction; what statistics *can* do now:
- prior-season (2023/24, 2024/25) governorate crop shares as **stratification
  priors and plausibility checks** on map-derived block shares (exactly the
  role SITES_AND_DESIGN §4.5.3 already assigns them);
- the MWRI rice-allotment framework as the *policy ground truth* for S4's
  no-rice control status (Menoufia is not a designated rice governorate) and
  for expected rice-share ordering S0 ≈ S1 > S3 > S4 ≈ 0.

**Access/cost/licence.** CAPMAS bulletins: free PDFs (Arabic) from
capmas.gov.eg (Releases → Annual publications), some products paid; FEWS NET
Data Explorer: free, registration for download; GAIN: free PDFs from
fas.usda.gov. Effort: hours (FEWS) to days (manual CAPMAS extraction).

**Claim it can support.** *Stratification priors + design justification only.*
Never 2026 validation.

---

## 7. In-situ soil moisture, flux/phenology cameras, university field stations

**ISMN — no Egyptian station found.** This audit searched the International Soil
Moisture Network (ismn.earth; now hosted by BfG/ICWRGC) and its network
listings: African ISMN coverage is sparse and concentrated in sub-Saharan
networks (e.g. TAHMO in Kenya/Ghana/Uganda/Rwanda/Nigeria/Côte d'Ivoire).
**No ISMN network or station in Egypt was found** in the portal listings or
secondary sources retrieved. Stated as an honest gap: to our knowledge there is
no public in-situ soil-moisture time series in the Delta usable for the D2
moisture-attenuation test — which is why SITES_AND_DESIGN already specifies
SMAP/ERA5-Land/NISAR-SM as *site-level* covariates. (A final direct check of
the ISMN station map filtered to Egypt is a 10-minute task at acquisition time;
expected result: empty.)

**Flux towers / phenology cameras.** No FLUXNET site and no PhenoCam-network
camera in the Nile Delta was located in this audit **[searched; none found]**.
Egyptian micromet work exists in the literature as campaign studies, but no
open, ongoing, Delta flux/phenocam dataset was identified. Do not cite any.

**Sakha Agricultural Research Station (ARC) — Kafr El Sheikh.** Sakha hosts
ARC's Rice Research and Training Center and is **inside S0's governorate, in
the same plain** — the single most relevant field institution for the paper.
Its output is a large agronomy literature (variety trials, planting-date and
nitrogen experiments, e.g. multi-cultivar trials at Sakha in Agronomy 2024,
14, 2137, DOI: 10.3390/agronomy14092137) reporting sowing/transplanting dates,
growth durations and yields for named rice cultivars — usable as *published
phenology-timing reference* for S0 (complementing §2's calendar). **No open
machine-readable Sakha dataset (repository deposit) was found**; trial data
live in paper tables. A collaboration/data request to ARC (Sakha/CLAC) is the
same institutional ask as §1 — combine them.

**Kafr El Sheikh University / Tanta University datasets.** Tanta University is
already the ground-data provider behind §2 and §4a — the natural academic
partner. No public repository dataset from either university covering our
windows was located **[searched; none found]**.

**Claim these can support.** *Phenology timing* (Sakha published trials +
calendars). For soil moisture: **none** — the paper must state the in-situ SM
gap plainly and lean on the pre-specified attenuation criterion's coarse-
resolution caveat (SITES_AND_DESIGN §6 already does).

---

## 8. Geotagged photos as weak reference (Mapillary et al.) — honest assessment

**What exists.** Mapillary (CC BY-SA 4.0 imagery; free API with token) has
*some* Egyptian coverage — e.g. dashcam sequences on Cairo's Ring Road dated
Aug 2021 surfaced in this audit. Coverage is contributor-driven and, in Egypt,
concentrated on urban highways.

**Assessment for Delta farmland.** No evidence was found of systematic
Mapillary coverage on Delta *rural/agricultural* roads, and none at all for
2026. Even where roadside sequences exist, they show field *edges* from a
moving vehicle, with unknown capture dates relative to phenological stage —
at best anecdotal confirmation that a roadside block was cropped/flooded on
one date. Google Street View coverage in rural Egypt is likewise sparse
**[general knowledge; not re-verified street-by-street in this audit]**.

**Verdict: not usable as reference data for this paper.** Effort-to-evidence
ratio is poor, dates will not match summer 2026, and a reviewer would rightly
discount it. The one legitimate use — spot-checking that a "non-crop control"
block (test D5) is genuinely water/urban — is already served better by
Sentinel-2/WorldCover. **Recommendation: skip; do not mention Mapillary in the
manuscript.** If a future field campaign happens, geotagged photos collected
*by the team* (e.g. via the WorldCereal RDM protocol) would be a different
matter — that is new data collection, outside this audit's "existing datasets"
scope, and should be proposed to Mohamed separately if wanted.

---

## 9. Ranked acquisition recommendation

| Rank | Source | Action | Cost/effort | Supports | When |
|---|---|---|---|---|---|
| 1 | FAO WaPOR Egypt crop maps 2023–24 (§5) | Download Sidi Ghazi + Zankalon layers; **verify Sidi Ghazi ∩ S0 overlap first**; clip to sites | Free; hours | Stratification (multi-crop shares at S0), methods cross-check | Now — before crop-share step (02b) is coded |
| 2 | Africa Rice Map 2023 (§4b) | Download Egypt tiles from Zenodo 10.5281/zenodo.13729353; clip to S0–S4 | Free; <1 h | Stratification (rice shares, D1/D3 strata) | Now |
| 3 | Cyran et al. calendar (§2) + GYGA + Sakha trials (§7) | Extract Table 3 calendar into the frozen plan's stage definitions; cite | Free; hours | Phenology timing (D3 flooding window, E3 stages) | Now — at plan freeze |
| 4 | FEWS NET Egypt / CAPMAS / GAIN (§6) | Pull governorate (and markaz where available) crop shares, latest available years (2023/24–2024/25); log that 2026 stats do not yet exist | Free; hours–days | Stratification priors, plausibility checks, S4 control justification | Now |
| 5 | WorldCereal 2021 (§3) | Download cropland/maize/cereals for the five windows (GEE asset is fastest) | Free; hours | Stratification cross-check (extent + maize prior), 2021 caveat stated | Now, as cross-check only |
| 6 | ARC/CLAC (Maze samples, §1) + Sakha (§7) | One combined collaboration/data-sharing request from Mohamed as corresponding author | Free; weeks–months, uncertain | Method validation + field labels for our own classification, if granted | Send early (long latency); never block pipeline |
| 7 | Tanta University (Cyran parcels §2; RIICE rasters §4a) | One combined request: parcel polygons/crop sequences + RIICE 2022 rasters | Free; weeks–months, uncertain | Stratification cross-check; 2022 rice layer if granted | Send with rank 6 |
| — | ISMN / flux / phenocam (§7) | None — no Egyptian asset found | — | — (state the gap in the paper) | — |
| — | Mapillary (§8) | Skip | — | — | — |

**What this buys the paper, in one paragraph for the manuscript's reference-data
section:** block crop shares come from field-trained published maps (WaPOR
2023–24 where available; Africa Rice Map 2023 for rice; our own Sentinel-2
classification cross-checked against both and against WorldCereal 2021);
phenology timing is anchored to a published field-derived Delta calendar
(Cyran et al. 2025) and ARC Sakha trial records; governorate statistics
(MALR/CAPMAS via FEWS NET) provide independent plausibility checks at
administrative scale; and the absence of (a) any public in-situ soil-moisture
series in Egypt and (b) official summer-2026 statistics (not published until
late 2027) is stated as a limitation. That is a *triangulated reference-data
design* — materially stronger than v1's "no ground data", and honest about
what it is not: it is not field validation of the 2026 season, and the
manuscript must not call it that.

---

## Sources consulted (verified during this audit, 30 Nov 2026)

- Maze et al. 2025, ISPRS J. 229:239–253 — DOI 10.1016/j.isprsjprs.2025.08.019
  (bibliographic record + abstract via ResearchGate/J-GLOBAL mirrors; no public
  data deposit located; article data-availability statement not retrieved).
- Cyran et al. 2025, JAG 142:104716 — DOI 10.1016/j.jag.2025.104716 (full text
  read in Workstream B; abstract/affiliations corroborated via DOAJ and
  ScienceDirect author pages in this audit).
- ESA WorldCereal: ESSD methods paper DOI 10.5194/essd-15-5491-2023; products
  Zenodo DOI 10.5281/zenodo.7875104; GEE asset ESA/WorldCereal/2021/MODELS/v100;
  RDM https://rdm.esa-worldcereal.org/ and Zenodo record 17288873 (Africa
  archives for 2021/2023/2024/2025 downloaded and listed — no Egypt dataset).
- RIICE Egypt: Zenodo record 7539805, DOI 10.5281/zenodo.7539805 (record
  contents: report PDF only).
- Africa Rice Map 2023: ESSD 17:1781–1805, DOI 10.5194/essd-17-1781-2025;
  dataset Zenodo DOI 10.5281/zenodo.13729353 (Egypt tiles listed on the record).
- FAO WaPOR Egypt crop-type data: FAO Agro-informatics dataset page "New crop
  type mapping data for Egypt" (fao.org; field campaign 15 May 2023–15 Oct
  2024; Zankalon/Sidi Ghazi/Mallawi areas and areas in feddan via the FAO
  WEPS-NENA results page); WaPOR portal wapor.apps.fao.org (Level-3 = 20 m).
- Statistics: CAPMAS Annual Bulletin of Statistical Crop Area and Plant
  Production (capmas.gov.eg); FEWS NET Data Explorer Egypt Data Book
  (help.fews.net, updated Jan 2026; MALR/CAPMAS via IFPRI/HarvestStat MENA,
  units to markaz/district); USDA GAIN EG2021-0011 (MWRI Decree 305/2020 rice
  allotments) and EG2026-0002 (Grain and Feed Annual, 11 Mar 2026), fas.usda.gov.
- ISMN: ismn.earth / ismn.bafg.de network listings (no Egypt network found);
  Dorigo et al. 2021, HESS 25:5749–5804, DOI 10.5194/hess-25-5749-2021.
- Sakha/ARC trials: e.g. Agronomy 2024, 14, 2137, DOI 10.3390/agronomy14092137
  (multi-cultivar rice trials at Sakha station, 2020–2021 seasons).
- Mapillary: mapillary.com coverage examples for Cairo (2021 sequences);
  imagery licence CC BY-SA 4.0.
