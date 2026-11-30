# Field Protocol — Ground-Validated Winter Campaign 2026/27 (Workstream G)

Status: **protocol for pre-registration**. The items in §10 are to be frozen into
`docs/ANALYSIS_PLAN_V2.md` as the Winter Arm Amendment **before the first field
visit**. Nothing in this document is a result. Budget figures are planning
estimates (marked EST) with assumptions stated, not quotations.

## 0. Why this campaign exists

The summer-2026 arm of the paper is retrospective by construction: NISAR
GCOV Provisional (P05023), optical NDVI as the only "truth", no ground data.
Reviewers at Q1 journals (RSE, ISPRS J.) treat the absence of ground
validation as a ceiling, and they are right to. That ceiling cannot be fixed
retrospectively — summer 2026 is harvested.

It **can** be fixed prospectively. Validated GCOV (`NISAR_L2_GCOV_V1`, CRID
P05036) covers acquisitions from **2026-10-21 onward** (docs/DATA_ACCESS.md),
i.e. the entire winter season 2026/27 that is in the ground *right now*
(wheat sown 10–30 Nov; berseem sown Sep–Oct; sugar beet sown Aug–Nov; faba
bean sown Oct–Nov [GYGA-Egypt]). A field campaign that starts within ~2 weeks
of 2026-11-30 catches emergence/early tillering and runs to harvest
(Apr–May), pairing **real field measurements** with **Validated** NISAR,
Sentinel-1 RTC and Sentinel-2/Landsat over the same fields — a pre-registered,
confirmatory arm that converts the paper's biggest weakness into its
strongest section.

Design inheritance: this protocol follows the frozen-plan discipline of v1/v2
(quality-only selection, exclusions logged, no outcome-driven changes) and the
contrast logic of `docs/SITES_AND_DESIGN.md`. Winter has **no flooded crop**,
so the winter arm is also the flooding-free control season for the RVI
mechanism question (Q3): if the L-band RVI anomaly of summer 2026 was a
paddy double-bounce phenomenon, it should not reproduce over winter
wheat/berseem at field level; if it does, the mechanism claim changes
accordingly (decision table in SITES_AND_DESIGN.md §5.5 applies unchanged).

---

## 1. Objectives — every measurement mapped to the quantity it validates

Paper claims that currently rest on satellite-vs-satellite agreement only,
and the field measurement that grounds each:

| # | Paper quantity / claim | Field measurement (this protocol) | What it validates |
|---|---|---|---|
| V1 | NDVI (Landsat/Sentinel-2) as greenness reference | Crop type per field (ground truth, not a map); fractional green cover (Canopeo); LAI proxy (PocketLAI) | That the optical signal over a *known* crop tracks *measured* canopy development; provides per-crop NDVI–cover/LAI calibration instead of a Delta-wide assumption |
| V2 | NISAR HV γ0 seasonality ↔ canopy volume growth (H-VOL) | Canopy height (mean of reps), fractional cover, LAI proxy, BBCH stage | Direct test of the volume-scattering story at field scale: HV vs measured canopy structure, per crop, with NDVI as covariate — not instead of it |
| V3 | NISAR HH γ0 seasonality ↔ soil moisture / surface scattering (H-SURF) | Surface soil moisture 0–5 cm: gravimetric (reference) + capacitive probe (all points); days since irrigation | The moisture-mediation test (SITES_AND_DESIGN §4.5, D2) at *field* resolution — removing the summer arm's coarse-SMAP limitation for this season |
| V4 | Flooding / double-bounce (H-DB) is paddy-specific | Standing-water status & depth at each point; irrigation method per field | Winter has no standing-water crop by design; any HH excess in winter cannot be stem–water double-bounce. Flooding log also catches atypical winter ponding (poor drainage, beet irrigation) so "no flooding" is measured, not assumed |
| V5 | Crop composition / strata used in the panel model | Farmer interview: crop, variety, planting date, field area; verified visually each round | Replaces map-derived crop shares (an acknowledged weak input, SITES_AND_DESIGN §4.5.3) with ground-truth crop labels for the sampled fields; anchors phenology timing (planting date ⇒ true crop age at each overpass) |
| V6 | Phenological stage alignment of SAR/optical features | BBCH stage per field per round (2-digit, principal + secondary) | Stage-stratified analysis (estimand E3) uses observed stage, not calendar assumptions; catches berseem cutting events (30–35-day cycle) that alias into 12-day SAR sampling |
| V7 | Sentinel-1 benchmark fairness | All of the above (shared) | The C-band vs L-band comparison (Q2) is evaluated against the *same* field truth, so any added-value claim for NISAR is not an artefact of a satellite-only reference |

**Primary validation estimands (to be frozen, §10):**
- **F1:** per-field Spearman/Pearson association between HV γ0 anomaly and
  measured canopy height / cover anomaly (within-field, across rounds),
  pooled by crop with field random effects — the field-level analogue of E1.
- **F2:** HH γ0 vs measured 0–5 cm volumetric soil moisture, per field-date,
  before and after partialling out cover/LAI (the field-level D2 test).
- **F3:** RVI (and HV−HH) trajectory by crop stratum vs BBCH stage —
  field-level D1, winter edition.

---

## 2. Sampling design

### 2.1 Sites and clusters

- **Primary cluster — S0 Kafr El Sheikh window** (centre 31.10 N, 30.95 E;
  El Hamoul–Sidi Salem plain). Fields drawn from 2–3 village clusters inside
  the window to keep a round driveable in one day (target: all S0 fields
  within a ~8 km radius sub-area per cluster-day; clusters chosen on the
  common-mask cropland of the summer processing so sampled fields sit inside
  the paper's existing S0 footprint).
- **Optional control subset — S4 Menoufia window** (centre 30.62 N, 30.95 E).
  Verified 2026-11-30 against CMR: S4 is covered by the **same three
  Validated tracks on the same dates** as S0 (§3), so the S4 subset rides
  the same visit calendar at zero extra satellite cost — it costs only
  field days. S4 winter (wheat/berseem dominant, negligible beet, no rice
  policy governorate) is the regional control for S0's beet/north-Delta mix.

### 2.2 Field count and stratification

**Target: 56 fields** (44 S0 + 12 S4). Effort/power reasoning:

- The statistical unit is the field-round. 56 fields × ~10 completed rounds
  ≈ 560 field-rounds; after the design's own effective-sample-size discount
  (temporal autocorrelation within field, cf. SITES_AND_DESIGN §4.4), this
  supports detecting per-crop correlations of ρ ≈ 0.4–0.5 within the two
  large strata (wheat, berseem) and pooled effects of ρ ≈ 0.3 — the range
  the summer arm suggests. Strata smaller than ~8 fields are descriptive.
- Effort cap: a 3-person team completes ~18–22 fields/day at this protocol's
  measurement load (§7), so 56 fields = 3 cluster-days per round worst case.
  Going beyond ~60 fields breaks the ±1-day overpass alignment, which is
  worth more than extra fields.

Stratification (S0, by expected winter area share and mechanism contrast):

| Stratum | S0 fields | S4 fields | Why |
|---|---|---|---|
| Wheat | 14 | 6 | Largest winter area; the reference cereal canopy (erect, no flooding) |
| Berseem (Egyptian clover) | 12 | 6 | Dense low canopy, repeatedly cut — the high-frequency phenology stress test; also the Delta's main winter forage, often grown in rotation/mixed with wheat |
| Sugar beet | 10 | 0 | North-Delta speciality (S0 governorate ranks first nationally); broad-leaf rosette canopy, long season into Feb–May harvest — structurally the most distinct canopy |
| Faba bean | 8 | 0 | Legume, erect sparse canopy; second phenological clock (flowering Feb) |
| **Total** | **44** | **12** | |

Recruitment rule: recruit **~20% over target per stratum** (i.e. ~68
candidate fields) at enrolment; fields lost to refusal, early ploughing or
access failure are replaced from the same stratum's candidate list *before
Round 2 only*. After Round 2 the panel is closed — replacements after that
would break the within-field design.

### 2.3 Field eligibility criteria (fixed in advance)

A field is eligible if **all** hold at enrolment:

1. Single winter crop (or a declared, stable intercrop — record it; mixed
   wheat+berseem is common and is its own recorded category, not an
   exclusion, but the mix must be noted in the interview).
2. Area ≥ 0.5 feddan (≈ 2,100 m²; 1 feddan = 4,200 m²). Rationale: at the
   GCOV analysis posting used by the pipeline, a field must contain at
   least one interior sampling point ≥ 40 m from every boundary (§2.4);
   smaller or very elongated fields cannot.
3. Not adjacent to a canal/road/building edge on all sides (at least one
   interior point must exist); fields bisected by a canal are split or
   rejected.
4. Farmer (or landholder) gives informed consent (§5.1) and expects to keep
   the crop until its normal harvest (ask directly; a field the farmer
   plans to cut early for fodder is recorded with that expectation).
5. Reachable by car + ≤ 10 min walk in winter conditions, and legally/
   practically accessible for repeat visits (no military/restricted land).
6. Field corners can be GPS-recorded (for later pixel extraction); if the
   farmer objects to corner mapping, centroid + sketch is the fallback and
   the field is flagged `boundary_quality = centroid_only`.

### 2.4 Within-field sampling points

- **3 points per field**, fixed for the season (flagged with a small
  bamboo/rebar marker at the field edge aligned to the point, or an offset
  landmark note if in-field markers would be removed).
- Placement: points on a rough triangle/transect covering the field's
  internal variability (head/middle/tail relative to the irrigation inlet —
  moisture gradients run inlet→tail in basin irrigation), each point
  **≥ 40 m from the nearest field boundary, canal or road** where field
  size allows (never < 20 m; if < 40 m, record actual distance in
  `edge_distance_m` — do not silently move the point between rounds).
  The 40 m rule = half the coarsest analysis cell used for field
  extraction plus GPS error, so a point's measurements describe the same
  ground the SAR pixel sees.
- At each point, per round: canopy height ×3 reps (within ~2 m of point),
  cover/LAI from the nadir photo + PocketLAI at the point, soil moisture
  probe ×3 reps, gravimetric sample at **point 2 only** (the middle point;
  §4.4), standing-water status, photos (§4.6).

### 2.5 Positioning / GPS accuracy

- Phone GNSS (±3–5 m typical) is sufficient: requirement is **reported
  accuracy ≤ 10 m** at capture; the field-sheet app/form must store the
  phone's reported accuracy (`gps_accuracy_m`) with every point record.
- Capture method: average-locate for ~30 s at each point on Round 1
  (most phone GPS apps / ODK / KoboToolbox record a point with accuracy);
  later rounds navigate back to the stored coordinate and re-record.
- Field polygon: walk the corners on Round 1 (4–8 vertices) where consent
  allows; store as a separate GeoJSON per field (`data/field/polygons/`).
  Polygons are what the pipeline uses to extract per-field SAR pixels —
  this is the step that upgrades the analysis unit from 500 m blocks to
  true fields for the winter arm.

---

## 3. Visit calendar — aligned to actual NISAR overpasses

### 3.1 Verified overpass record (CMR, queried 2026-11-30)

Unauthenticated CMR granule query, `NISAR_L2_GCOV_V1` (Validated, P05036),
bbox intersecting the S0 window. Three tracks cover S0, each on an exact
12-day repeat, verified over three consecutive cycles (034–036):

| Track | Geometry | Frame | Local pass time* | Verified Validated dates |
|---|---|---|---|---|
| 007 | Descending | 073 | ~18:42 EET (16:42 UTC) | 2026-10-24, 11-05, 11-17 |
| 028 | Ascending | 017 | ~05:08 EET (03:08 UTC) | 2026-10-26, 11-07, 11-19 |
| 129 | Ascending | 017 | ~05:16 EET (03:16 UTC) | 2026-11-02, 11-14, 11-26 |

\* UTC times from granule IDs; EET = UTC+2.
The same query over the S4 window returns the **same tracks and dates**
(swaths cover both windows), so one calendar serves both clusters.
Future dates below are the deterministic +12-day continuation of the
verified cycles — NISAR's repeat is exact — but each projected date must be
**confirmed in CMR ~3 days before its round** (ingest latency and any
mission safing events are real; a missed acquisition converts the round to
Sentinel-1/2-only and is logged, not hidden).

### 3.2 Primary geometry and round anchoring

Per SITES_AND_DESIGN §2.4, one primary geometry per site-season:
**track 129 ascending** (continuity with v1's summer stack, same frame 017).
Field rounds anchor to 129 dates. Tracks 028 (5–7 days before 129 in each
cycle) and 007 (2 days after 028) are secondary geometries: the field state
measured on the round is interpolated to those dates by the analysis
(pre-specified; phenology moves slowly relative to 5–7 days except at
berseem cuts and irrigation events, which the per-round log captures).

**Timing rule:** visit on the overpass day or the day after (**+0/+1**),
never before (a pre-pass irrigation would falsify the moisture state the
radar saw). Ascending passes are ~05:16 local — a same-day morning visit
measures the field 3–6 h after acquisition; start rounds at 08:00–09:00
and record `hours_since_irrigation` honestly from the farmer/log. If a
farmer irrigates on the morning of the visit *after* the pass, that is
exactly why `days_since_irrigation` and standing-water are recorded at
every point, every round.

### 3.3 Round calendar (Dec 2026 – Apr 2027)

12 rounds on the 129 cycle. Each round = S0 cluster day(s) on +0/+1, plus
an S4 day on +1/+2 for rounds where the S4 subset is active (rounds 1–10;
S4 wheat/berseem harvest timing matches S0 closely enough to share rounds).

| Round | NISAR 129 overpass | Field window (±) | Expected crop stage (Delta calendar) | Round priority |
|---|---|---|---|---|
| R1 | 2026-12-08 | Dec 8–9 | Wheat tillering starts; berseem 1st–2nd cut; beet canopy closing; faba branching | **Enrolment round** (points, polygons, interviews) — startable by Dec 8 if recruitment starts Dec 1 |
| R2 | 2026-12-20 | Dec 20–21 | Tillering; berseem regrowth | Full |
| R3 | 2027-01-01 | Jan 1–2 (holiday — pre-agree team availability, or Jan 2 only, compressed) | Wheat tillering→stem extension; beet full cover | Full (flag holiday risk) |
| R4 | 2027-01-13 | Jan 13–14 | Stem extension; faba flowering starts | Full |
| R5 | 2027-01-25 | Jan 25–26 | Wheat jointing; beet peak cover | Full |
| R6 | 2027-02-06 | Feb 6–7 | Wheat booting; faba pod set; first beet harvests begin (early-sown) | Full |
| R7 | 2027-02-18 | Feb 18–19 | Wheat heading; berseem late cuts | Full |
| R8 | 2027-03-02 | Mar 2–3 | Wheat anthesis; faba pod fill | Full |
| R9 | 2027-03-14 | Mar 14–15 | Wheat grain fill; beet harvest peak | Full |
| R10 | 2027-03-26 | Mar 26–27 | Grain fill→ripening; faba senescence | Full |
| R11 | 2027-04-07 | Apr 7–8 | Wheat ripening; faba harvest | Reduced OK (drop harvested fields as they exit — logged, expected) |
| R12 | 2027-04-19 | Apr 19–20 | Wheat harvest window (15 Apr–10 May); stubble/bare | **Closing round** — harvest-state + post-harvest bare-soil reference (valuable: bare-soil HH/HV baseline per field) |

The 129 cycle dates above are the exact +12-day continuation of the
verified 2026-11-26 granule: 2026-12-08, 12-20, 2027-01-01, 01-13, 01-25,
02-06, 02-18, 03-02, 03-14, 03-26, 04-07, 04-19. (Weekday labels are
deliberately not asserted — the dates are the commitment, each confirmed
against CMR before its round per §3.1.)
Secondary-geometry dates for the record: **028 A**: 2026-12-01, 12-13,
12-25, 2027-01-06, 01-18, 01-30, 02-11, 02-23, 03-07, 03-19, 03-31, 04-12,
04-24. **007 D**: 2026-11-29 (projected; confirm in CMR), 12-11, 12-23,
2027-01-04, 01-16, 01-28, 02-09, 02-21, 03-05, 03-17, 03-29, 04-10, 04-22.

**Minimum round set (pre-specified):** if team capacity fails, rounds may
be dropped only in this order — R3 (holiday), R11, R9 — leaving ≥ 9 rounds.
Dropping any other round, or two consecutive rounds, triggers the
minimum-viable-campaign review (§9), not silent continuation.

---

## 4. Measurement SOPs (phone-based, low-cost)

General rules: same observer pairs where possible; instruments checked
against each other at the start of every round (inter-observer height/
cover comparison on one shared field — log it in `qa_interobserver`);
all readings recorded in the field form *at the point*, never from memory
in the car.

### 4.1 Crop type & phenology (BBCH)

- Crop type confirmed visually each round (catches replanting/mix changes);
  discrepancies with the interview are logged, and the *observed* crop is
  what the analysis uses.
- BBCH: record the 2-digit BBCH code for the field's dominant stage
  (stage covering ≥ 50% of plants at the 3 points), using the crop-specific
  BBCH scales (cereals for wheat; analogous published scales for faba bean
  and sugar beet; for berseem record BBCH-analogue: growth stage +
  **days since last cut** and **cut number**, which matter more for clover
  than BBCH digits). One printed laminated BBCH card per observer (Arabic
  translations of stage names agreed at training, §7.1).
- Berseem special rule: if a cut happened since the last round, record
  `cut_since_last_visit = yes`, cut date (ask farmer), and measure
  stubble/regrowth height as-is — never skip a just-cut field; the
  saw-tooth is signal, not noise (SITES_AND_DESIGN §6).

### 4.2 Canopy height

- Rigid 2 m folding ruler or marked bamboo staff. At each point, 3 reps:
  height of the canopy's main leaf layer (not the single tallest stem) at
  arm's length in 3 directions. Record all 3 reps (cm) — the sheet stores
  rep values, means are computed in processing, never in the field.
- Beet/berseem (prostrate/rosette): height = top of canopy layer as-is;
  do not lift leaves.

### 4.3 Fractional cover & LAI proxy

- **Canopeo** (free, Oklahoma State Univ.): nadir photo at 1.2 m height
  (use a marked selfie-stick/monopod for consistent height), taken at each
  point; the app's green-cover % is recorded, and the photo itself is
  saved as the point's nadir photo (§4.6) — one capture serves both.
  Canopeo settings frozen at training (default Canopeo thresholds; record
  app version in the round log). Avoid midday harsh shadow bias by
  working 08:00–15:00 and shading the frame with the observer's body
  consistently (same side).
- **PocketLAI** (free, Univ. of Milan) or equivalent gap-fraction app:
  one reading per point (device at ground level, standard protocol),
  recorded as `lai_proxy`. PocketLAI is a *proxy* — the manuscript will
  call it that; its role is relative within-field change and cross-check
  on Canopeo, not absolute LAI truth.
- Cross-check rule: if Canopeo cover and PocketLAI disagree wildly with
  the BBCH stage (e.g. cover < 10% at wheat heading), re-measure once and
  flag `qa_flag = remeasure` with a note.

### 4.4 Soil moisture (the campaign's reference-grade measurement)

L-band γ0 responds to dielectric constant of roughly the **top ~5 cm**;
the protocol measures exactly that layer, two ways:

- **(a) Capacitive/resistive probe — every point, every round.** A
  handheld capacitive soil-moisture meter (generic 3-in-1 or RS485-probe
  class; EST §8) pushed fully into the soil at 3 spots within 1 m of the
  point; record all 3 readings (%) plus the probe's raw/relative reading
  if shown. Probes of this class are *relative* instruments — they are
  never reported as absolute moisture; they are calibrated per soil type
  against (b).
- **(b) Gravimetric — reference, point 2 of every field, every round**
  (rounds R1–R12; if lab access fails on a round, freeze-dry protocol:
  seal, weigh within 48 h — log the delay). Take a ~100–150 g sample of
  the 0–5 cm layer (trowel slice, avoid surface litter), into a pre-
  labelled airtight tin/bag; record wet weight same day (0.01 g pocket
  scale), dry at 105 °C for 24 h (university/lab oven — arrange access
  *before* R1; §9 risk), record dry weight. Volumetric moisture =
  gravimetric × bulk density; bulk density measured once per field in R1
  (known-volume core/ring of the 0–5 cm layer, 1 per field at point 2).
- Calibration: per site (S0 clay vs S4 clay vs any sandy fringe field),
  regress probe % on gravimetric volumetric % across rounds; the fitted
  per-soil calibration converts all probe readings to estimated
  volumetric moisture with a stated error. Calibration data are part of
  the published supplement — cheap probes with an honest calibration beat
  no moisture data by a wide margin, and beat an uncalibrated expensive
  probe too.
- Depths beyond 5 cm (a 5–15 cm gravimetric on a 10-field subset each
  round) are optional context for irrigation interpretation; they are
  not a validation target and must not delay the round.

### 4.5 Irrigation / flooding log

Per point, per round:
- `standing_water`: none / partial (< 50% of point area) / full; if any,
  `standing_water_depth_cm` (ruler at point, 1 reading).
- `days_since_irrigation`: from the farmer (ask at each round — Delta
  winter irrigation intervals are typically 12–20 days for wheat, shorter
  for berseem/beet) cross-checked against field wetness; if the farmer is
  absent, record from probe/gravimetric state and flag
  `irrigation_source = observed_only`.
- Field-level (interview/update each round): irrigation source (canal /
  groundwater well / mixed), method (basin/furrow), any drainage problem
  or unusual ponding, fertilisation/pesticide events since last round
  (date + type, coarse), any cut/harvest/grazing event with date.

### 4.6 Photo protocol (standardised)

Per point per round, 5 photos, phone camera, HDR off, flash off:
1. **Nadir** at 1.2 m (the Canopeo capture — doubles as cover source).
2–5. **Four cardinal obliques** (N/E/S/W) from the point at chest height,
~45° down-angle, showing canopy structure to the horizon of the field.
Plus per field per round: 1 context photo from the field corner showing
the whole field + a photo of the field's marker/ID card held in frame
first (the ID card photo is the filename anchor — it makes mislabelled
photos recoverable). Photo filenames per §6.2; originals are never
edited/filtered.

### 4.7 Farmer interview (enrolment + short update each round)

Enrolment interview (~10 min, Arabic, §5.1 consent first): crop, variety
name as the farmer states it, planting date (ask against local calendar
anchors — e.g. relative to a known holiday/market day — if the farmer
doesn't keep dates), field area in feddan/qirat, seed source (optional),
irrigation source & typical interval, drainage, expected harvest timing,
previous crop (rotation context), phone number (optional, for visit
coordination — stored separately from the published dataset, §6.4).
Per-round update (2 min): irrigation since last visit (date), any cuts/
events, any problem (pests, lodging, water shortage), expected next
irrigation if known.

---

## 5. Consent and ethics

### 5.1 Consent wording (read aloud in Arabic; English is the record copy)

**Arabic (spoken):**
> إحنا فريق بحثي من جامعة/جهة بحثية بنعمل دراسة عن متابعة المحاصيل الشتوية
> (القمح والبرسيم والبنجر والفول) باستخدام صور الأقمار الصناعية. بنطلب
> إذن حضرتك إننا نزور الأرض دي كل حوالي ١٢ يوم من ديسمبر لحد الحصاد،
> ونقيس طول الزرع ونسبة الغطا الأخضر ورطوبة التربة السطحية، ونصوّر الزرع
> بس — مش الأشخاص. القياسات دي مش هتضر الزرع، ومش هناخد عينات غير شوية
> تراب صغيرين. اسمك ورقم تليفونك مش هيتنشروا في أي حتة، والنتائج هتتنشر
> كأرقام مجمعة عن المنطقة بس. المشاركة اختيارية، وتقدر توقفها في أي وقت
> من غير ما تقول سبب. لو وافقت، هنحتاج بس نعرف نوع المحصول وتاريخ
> زراعته ونظام الري.

*(Bracket note for the team, not read aloud: replace "جامعة/جهة بحثية" with
the team's actual affiliation before first use; if the team has no
institutional affiliation, say "فريق بحثي مستقل" — never claim an
affiliation that does not exist.)*

**English (record copy):**
> We are a research team studying winter crops (wheat, berseem, sugar
> beet, faba bean) using satellite imagery. We ask your permission to
> visit this field about every 12 days from December until harvest, to
> measure crop height, green cover and surface soil moisture, and to
> photograph the crop only — not people. Measurements will not damage
> the crop; the only samples taken are small soil samples. Your name and
> phone number will never be published; results are published only as
> aggregated numbers for the area. Participation is voluntary and you
> may stop it at any time without giving a reason. If you agree, we will
> also ask about the crop type, planting date and irrigation practice.

Consent is recorded in the field sheet (`consent_given = verbal_yes`,
date, observer) — verbal consent with a logged record is proportionate
for non-invasive agricultural observation; if any institution the team
publishes under requires written consent/IRB, that requirement supersedes
this protocol and must be settled before R1 (flagged in §10). No payment
is offered; a printed photo of the farmer's field from the satellite
(Sentinel-2 print) at season end is a suggested, non-cash thank-you.

---

## 6. Data management

### 6.1 Field sheet (one row per point per visit)

Template: `data/field/field_sheet_template.csv` — the CSV schema is the
contract; paper backup sheets are printed copies of the same columns.
Field-level attributes (interview) are recorded on the point-1 row of the
enrolment round and updated on the point-1 row of later rounds; processing
joins them to the field. Controlled vocabularies: `crop_type` ∈
{wheat, berseem, sugar_beet, faba_bean, wheat_berseem_mix, other};
`standing_water` ∈ {none, partial, full}; `consent_given` ∈ {verbal_yes};
free text only in `notes` / `events_since_last_visit`.

### 6.2 Naming

- Field ID: `<site>-<stratum code><nn>` — e.g. `S0-W07` (wheat #7),
  `S0-B03` (berseem), `S0-SB05` (sugar beet), `S0-FB02` (faba), `S4-W04`.
  IDs are assigned at enrolment and never reused, even if a field exits.
- Point ID: `<field_id>-P<1|2|3>`.
- Photo filename: `<field_id>_R<round>_<point>_<<view>.jpg` where view ∈
  {nadir, N, E, S, W}; field context/ID-card photos:
  `<field_id>_R<round>_CTX.jpg`. Phones set to save original filenames are
  renamed the same evening during upload (§6.3) using the ID-card photo as
  anchor — renaming is a checklist item, not an afterthought.
- Soil samples: tin/bag label = `<field_id>_R<round>_P2_SM` (+ `_BD` for
  the R1 bulk-density core).

### 6.3 Same-day routine (non-negotiable)

1. Evening of each field day: upload the day's form export (KoboToolbox/
   ODK or CSV) and photos to `data/field/raw/round_<nn>/` (cloud mirror
   first if connectivity is poor; local copy is not deleted until the
   mirror is verified).
2. Rename photos per §6.2; check the count: expected =
   fields visited × (3 points × 5 photos + 2 context) — a mismatch is
   resolved that evening while memory is fresh.
3. Enter gravimetric wet weights; start the drying batch; log dry weights
   next day into the same sheet (`sm_dry_weight_g`).
4. Append the day's rows to the season master sheet
   `data/field/field_sheet_2026-27.csv` (the template with data), run the
   QA checks (§6.5), and write 3 lines in the round log
   (`data/field/round_log.md`): fields done, problems, CMR confirmation
   status of the next overpass.

### 6.4 Repo layout

```
data/field/
  field_sheet_template.csv      <- schema (this workstream)
  field_sheet_2026-27.csv       <- season master (grows by rounds)
  fields_register.csv           <- one row per enrolled field (stratum,
                                   farmer first name only, cluster, status)
  polygons/<field_id>.geojson   <- Round-1 corner walks
  photos/round_<nn>/...         <- renamed originals (may live in a
                                   Git-LFS / external store if size demands;
                                   the repo keeps the manifest)
  photos_manifest.csv           <- filename, field, round, point, view, sha256
  soil_lab_log.csv              <- sample id, wet/dry weights, batch, dates
  round_log.md
  consent_log.csv               <- field_id, date, observer, verbal_yes
```
Farmer phone numbers and full names **never** enter the repo: the register
keeps first name + village only; contact details live in one team member's
phone, referenced by field ID. Published supplements contain field IDs,
coordinates (field centroid, which is inherent to a remote-sensing paper)
and measurements — no personal data.

### 6.5 QA checks (run after every round; failures logged, not edited away)

- Range checks: height 0–250 cm; cover 0–100%; BBCH valid for the crop;
  probe readings within device range; gravimetric moisture 0–80%.
- Consistency: observed crop = enrolled crop (or a logged change event);
  standing_water = full with depth 0 is an error; days_since_irrigation
  must not decrease by more than elapsed days between rounds.
- Completeness: every active field has 3 point rows per round or an
  explicit `visit_status` (inaccessible / harvested / farmer_absent /
  exited) — silent gaps are prohibited.
- Spatial: point coordinates within the field polygon (or within 15 m of
  the Round-1 coordinate); GPS accuracy ≤ 10 m or flagged.
- Photo manifest count vs §6.3 expectation.

---

## 7. Effort

### 7.1 Before Round 1 (one-off, ~1 week, startable immediately)

| Task | Who | Effort |
|---|---|---|
| Training half-day: SOPs, BBCH cards, Canopeo/PocketLAI settings, inter-observer calibration on 2 practice fields | All 3 | 0.5 day × 3 |
| Recruitment: village-cluster selection inside S0 (and S4), farmer visits, consent, candidate list ~68 fields | 2 members | 3–4 days total |
| Equipment purchase & check (§8); oven access arranged (university lab / agricultural research station in Kafr El Sheikh or Tanta — confirm *in writing* from the lab contact) | 1 member | 1 day + lead time |
| Round-1 materials: ID cards, markers, printed backup sheets, tins labelled | 1 member | 0.5 day |

### 7.2 Per round

- Field measurement: 56 fields × ~20 min (3 points × ~6 min + interview
  update) ≈ 19 team-hours of pure measurement + intra-cluster driving
  ≈ **3 field-days per round** for the 3-person team working as one crew
  (S0: 2 days; S4: 1 day), or ~2 days if the team splits into a 2-person
  crew (S0) + 1-person (S4 is 12 fields — solo is feasible but paired is
  preferred for safety/quality; default is one crew, 3 days).
- Same-day data routine (§6.3): ~1.5 h for one member each field day.
- Gravimetric lab: ~1 h per round batch (weigh/dry/weigh) for one member.

### 7.3 Season totals

- 12 rounds × 3 field-days = **36 field-days = 108 person-days** of field
  work, + ~15 person-days preparation/recruitment, + ~10 person-days lab/
  data management ≈ **~130 person-days total** across the 3-person team
  (≈ 43 days each, spread over Dec 8 – Apr 20). This is the honest full
  cost; §9 gives the minimum-viable version at roughly half of it.

---

## 8. Budget (ESTIMATES — EGP, Nov 2026 prices, to be confirmed at purchase)

Assumptions: team already owns Android smartphones with GPS + cameras
(Canopeo and PocketLAI are free); a car is available to the team and only
fuel + occasional hire are costed; oven access is in-kind via a university/
research-station lab (if commercial drying is needed, add a line).

| Item | Spec / note | EST (EGP) |
|---|---|---|
| Capacitive soil-moisture meters ×2 | Handheld probe class (1 working + 1 spare); relative instrument, calibrated per §4.4 | 3,000–7,000 |
| Pocket scale 0.01 g ×1 | For gravimetric wet/dry weights | 800–2,000 |
| Soil tins/bags, trowel, core ring | ~70 tins (reused), labels, bulk-density ring | 1,000–2,000 |
| Folding rulers / marked staffs ×3, measuring tape | One per observer | 600–1,200 |
| Monopods/selfie sticks ×3 | Fixed 1.2 m nadir height | 450–900 |
| Field markers (bamboo/rebar + flag tape), ID cards, printing (BBCH cards, backup sheets) | Season consumables | 800–1,500 |
| Power banks ×2, spare SD/storage | Field-day insurance | 1,200–2,500 |
| **Equipment subtotal** | | **~8,000–17,000** |
| Transport — fuel | 36 field-days; S0 clusters ~40–70 km/day from base, S4 days longer (~120 km); EST 600–900 EGP fuel/day | 22,000–32,000 |
| Transport — car hire contingency | If team car unavailable ~6 of 36 days @ EST 1,500–2,500/day | 0–15,000 |
| Consumables & misc (sample bags, batteries, printing, phone credit/data) | Season | 3,000–5,000 |
| Farmer thank-you prints | Sentinel-2 field prints ×56 at season end (optional) | 1,500–3,000 |
| **Season total (EST)** | | **~35,000–72,000 EGP** |

For scale: this is roughly the cost of the JAG article-processing charge's
fraction — and it is the only spend in the project that buys a *new class
of evidence* rather than more processing of existing data.

---

## 9. Risks, mitigations, and the minimum viable campaign

| Risk | Likelihood / impact | Mitigation (pre-agreed) |
|---|---|---|
| Farmer refusals at recruitment | Medium / low | 20% over-recruitment per stratum (§2.2); recruit through a local contact (agricultural cooperative / village agronomist) rather than cold approaches; consent script emphasises non-invasive + voluntary (§5.1) |
| Farmer withdraws / ploughs early / sells crop mid-season | Medium / medium | Exit is a *recorded outcome*, not a failure: log exit round + reason; field contributes its completed rounds to the panel (unbalanced by design). Panel tolerates ~20% attrition before strata thin out |
| Crop change or intercrop change mid-season | Low–medium / medium | Observed-crop rule (§4.1): the analysis uses what is seen; a changed field is re-stratified from the change round and flagged |
| Berseem cut the day before a round | High / low | Expected and handled by the cut-logging rule (§4.1); never a reason to skip |
| Irrigation on visit morning after the pass | High / low | Recorded via days-since-irrigation + standing water (§4.5); morning-start rule (§3.2) bounds the mismatch; sensitivity flag exists in the sheet |
| Oven/lab access fails | Medium / high (kills gravimetric reference) | Arrange before R1 with a named backup lab; fallback: airtight storage + weigh ≤ 48 h; second fallback: probe-only moisture with calibration transferred from completed rounds — degrade gracefully, document in supplement |
| Probe failure/loss | Medium / low | Two probes purchased (§8); cross-check readings between probes weekly on one field |
| Phone loss / photo mislabelling | Low / medium | Same-day upload + ID-card anchor photo + manifest count check (§6.3) make a lost day recoverable and mislabels detectable |
| NISAR missed acquisition / safing | Low / medium | CMR confirmation before each round (§3.1); round proceeds as Sentinel-1/2-paired (field data are sensor-agnostic — they validate S1 too, so the day is never wasted) |
| Team availability (exams, work, Jan 1 holiday round R3) | High / medium | Pre-agreed round-drop order (§3.3); roles rotate so any 2 of 3 can run a round at reduced field count (drop S4 that round first, then lowest-priority S0 stratum overflow) |
| Security/access issues at a cluster | Low / high | Cluster substitution from the candidate list; never argue access — withdraw and log |

**Minimum viable campaign (MVC) — if only ~20 fields are feasible:**
- 20 fields, **S0 only**: wheat 8, berseem 6, sugar beet 6 (drop faba
  stratum and the S4 subset; faba/S4 become future work, stated as such).
- Rounds: R1, R2, R4, R5, R7, R8, R10, R12 (8 rounds, ~24-day spacing
  accepted and stated — phenology resolution halves; BBCH + cut/irrigation
  logs carry the between-round story).
- All SOPs unchanged (a small campaign with full SOPs beats a large one
  with sloppy ones); gravimetric at point 2 is **retained** — it is the
  reference that makes the moisture claim real.
- Effort ≈ 8 rounds × 1.5 field-days ≈ 12 field-days (~36 person-days) +
  prep; budget ≈ **15,000–30,000 EGP (EST)**.
- What the MVC still buys: field-level F1/F2/F3 estimands for 3 crops,
  per-crop NDVI–cover calibration, and a genuine "validated against field
  measurements" sentence in the paper. What it loses: faba contrast,
  regional control, and power for ρ < ~0.5 within strata — the manuscript
  scopes its winter claims accordingly.

---

## 10. Pre-registration — what gets frozen before the first visit

To be copied into `docs/ANALYSIS_PLAN_V2.md` as the **Winter Arm
Amendment**, timestamped and hashed like the v1 plan, **before R1**:

1. This protocol's version + the field-sheet schema (template CSV hash).
2. Site clusters, stratum targets (§2.2), eligibility rules (§2.3),
   point-placement rules (§2.4) and the closed-panel rule (no replacements
   after R2).
3. Primary geometry (track 129 A) and the round calendar (§3.3),
   including the pre-agreed round-drop order and the MVC trigger.
4. The validation estimands F1–F3 (§1) and their estimators, mirroring
   the summer arm's E1/E4 machinery (within-unit anomalies, first
   differences, block bootstrap over fields, ESS reported).
5. The mechanism decision rule: winter RVI behaviour enters the
   SITES_AND_DESIGN §5.5 decision table as the flooding-free stratum —
   the conclusion language for each outcome is fixed now, not after
   seeing the trajectories.
6. Exclusion/QA rules (§6.5) and the rule that exclusions are logged with
   reasons and reported in the supplement.
7. Consent text (§5.1) as actually read, and the team's affiliation
   wording; any institutional IRB/written-consent requirement resolved
   and recorded.
8. Authorship/acknowledgement note: farmers are acknowledged collectively
   (village level); no farmer is an author; field-team roles (who
   measured what) recorded per round in the round log for the paper's
   CRediT statement.

**First actions for Mohamed's team (this week):**
1. Confirm the affiliation wording + any IRB requirement (§5.1/§10.7).
2. Pick the S0 village clusters and start recruitment visits (target:
   candidate list complete by Dec 5, enrolment at R1 on Dec 8–9).
3. Arrange oven access (named lab + backup) and buy the §8 equipment.
4. Half-day team training + inter-observer calibration.
5. Freeze the Winter Arm Amendment (§10) in the analysis plan.

---

## Sources

- CMR granule query (unauthenticated, run 2026-11-30):
  `NISAR_L2_GCOV_V1`, S0 and S4 bboxes, 2026-10-21 → 2027-05-01 —
  §3.1 dates/track/frame/pass-times are read from returned granule IDs.
- docs/DATA_ACCESS.md (Validated availability from 2026-10-21; CRID
  P05036; SME2/SMAP caveats).
- docs/SITES_AND_DESIGN.md (site definitions S0/S4, crop calendars §2.2,
  estimands §3.3, confounder strategy §4.5, RVI decision table §5.5).
- GYGA Egypt crop calendars (wheat 10–30 Nov sowing, 15 Apr–10 May
  harvest; berseem cuts every 30–35 days; sugar beet sown Aug–Nov,
  harvested Feb–May) — as cited in SITES_AND_DESIGN.md.
- Canopeo (Oklahoma State University) and PocketLAI (University of
  Milan) — free research apps for fractional green cover and LAI proxy.
