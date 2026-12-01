# Work Package A — Audits for the Q1 Revision (§§3, 10, 13, 15)

*RevA, 2026-12-01. New files only; no frozen results, `manuscript/manuscript.md`
or `manuscript/supplementary.md` were edited. Companion outputs:
`src/09a_maturity_all_sites.py`, `results/tables/revA_maturity_all_sites.json`,
`results/tables/revA_smap_ampm.json`. Conventions honoured throughout: NDVI is a
comparator, never ground truth; no validation language for 2026 data; S4 is
"low-rice"; the pooled decision table matched NO row.*

---

# Part 1 — §3 Literature and novelty audit

Searches run 2026-12-01 (public web only): actual-NISAR agriculture 2025–2026;
NISAR preprints (EGUsphere / ESSOAr / arXiv); IGARSS 2026 first-year NISAR
programme; negative / anomalous RVI–NDVI reports; dual-pol RVI soil-moisture
confounding. **Headline: no peer-reviewed paper and no preprint using actual
NISAR L-band data for agriculture/crops was found other than the soil-moisture
evaluation already cited as [3].** The actual-data agriculture record so far is
conference abstracts, one institutional (non-peer-reviewed) S-band report, and
the mission's own product notices. That strengthens — but also time-stamps —
the manuscript's "among the first" framing.

## 1.1 New references to add (numbered suggestions N1–N8)

| # | Full citation | DOI / URL | What it shows | Effect on novelty statements |
|---|---|---|---|---|
| N1 | IIRS / ISRO, "C3 vs C4 in Kharif season 2026 peak growth stages — analysis through Indian NISAR S-band data: a comparative approach", *Sudoor Manthan — IIRS Science Portal*, published 2026-11-16 (institutional report, **not peer-reviewed**) | https://science.iirs.gov.in/c3-vs-c4-in-kharif-season-2026-peak-growth-stages-analysis-through-indian-nisar-s-band-data-a-comparative-approach/ | Actual NISAR **S-band** GCOV dual-pol (HH stack), 3 dates (12 Jul, 29 Aug, 10 Sep 2026) over Haryana/UP: C3 (paddy/pulses) vs C4 (sugarcane/maize) contrast; July soil-moisture signature in sugarcane later overridden by crop growth; stagnant water in C3 in July with backscatter rising as the crop grows; compared against Sentinel-1A | **Qualifies** any unqualified "first actual-NISAR agricultural analysis" reading: an actual-data NISAR crop analysis exists, but it is S-band, 3-date, qualitative FCC interpretation, non-peer-reviewed, and not an L-band backscatter–greenness panel evaluation. Does **not** weaken the L-band / panel / benchmark claims. Cite in §1 or §5.2 as the only other actual-data crop use located |
| N2 | Prieto-Sanchez, M., Almendra, L., Judge, J., Abdelkarim, M., Shoemaker, L., Sieg, H., "Evaluating NISAR Soil Moisture Product During the Growing Season in North-Central Florida", IGARSS 2026, paper WEP2.PE.7 (conference abstract) | https://2026.ieeeigarss.org/view_paper.php?PaperNum=3705&SessionID=1728 | Actual NISAR SME2 soil-moisture product evaluated over a growing-season agricultural site (Florida) | Qualifies: mission-side agricultural evaluation activity exists at conference level; not a GCOV backscatter–NDVI study. Optional cite; abstract-only, do not cite as a finding |
| N3 | Shaju, A.P., Gupta, V., Gawai, D.P., et al., "Impact of Vegetation Heterogeneity on NISAR Backscatter Variability in a Heterogeneous Cropping System in Southern India", IGARSS 2026, paper WEP2.PE.6 (conference abstract) | https://2026.ieeeigarss.org/view_paper.php?PaperNum=3082&SessionID=1728 | Actual NISAR backscatter variability over a heterogeneous (smallholder-like) cropping system in southern India | Closest conference analogue in spirit (heterogeneous cropping, actual NISAR backscatter). Abstract-only; cite at most as "early conference activity", never as evidence. Slightly qualifies "no actual-data crop backscatter work exists" if read absolutely — the manuscript does not currently say that |
| N4 | Gupta, V., Shaju, A.P., Gawai, D.P., Judge, J., Muddu, S., "Enhanced Temporal Resolution of Soil Moisture Through Integration of NISAR, Sentinel-1A and EOS-04 Observations in Heterogeneous Indian Agricultural System", IGARSS 2026, session WE3.R17.2 (conference abstract); companion cal/val abstract WE2.R17.4 (Shaju et al., NISAR SM over southern-India cropping systems) | https://2026.ieeeigarss.org/view_session.php?SessionID=1727 | Actual NISAR data fused with Sentinel-1 for soil moisture over Indian agriculture | Same status as N2/N3: conference-level, soil-moisture product focus. No effect on the GCOV panel claims |
| N5 | NASA Earthdata / ASF, "NISAR validated L-band data products are now available", Data Release, issued 2026-11-07 (validated L0–L2 products, CRID P05036, released 2026-11-06); and ASF NISAR Data User Guide, "NISAR Products — Provisional Product Known Issues" (updated 2026-07-30) | https://www.earthdata.nasa.gov/data/alerts-outages/nisar-validated-l-band-data-products-now-available ; https://hyp3-docs.asf.alaska.edu/nisar-docs/provisional-known-issues/ | (i) Validated collection exists from 2026-11-06 with CRID P05036 — the authoritative source for §3.6/§4.7. (ii) **Provisional (CRID P05023) known issue: relative phase between polarimetric channels is not fully calibrated (59° phase-imbalance correction for coherent dual-pol/quad-pol analysis; HHHV/HVVH-type GCOV cross-terms affected; the diagonal HHHH/HVHV intensity layers this study uses are listed as unaffected)** | Supports §2.2/§3.6 as written and gives §5.4 a citable, bounded maturity caveat: the intensity-only analysis is not exposed to the documented phase issue, but Provisional calibration is explicitly "limited-site" per ASF. **Add both to §2.2/§5.4** |
| N6 | Bhogapurapu, N., Dey, S., Mandal, D., Bhattacharya, A., Karthikeyan, L., McNairn, H., Rao, Y.S., "Soil moisture retrieval over croplands using dual-pol L-band GRD SAR data", *Remote Sens. Environ.* 271 (2022) 112900 | https://doi.org/10.1016/j.rse.2022.112900 | A dual-pol L-band vegetation descriptor (DpRVIc, built from the cross/co-pol ratio q) is used **as the vegetation correction inside a soil-moisture retrieval** over croplands — i.e. at L-band the ratio family is documented to carry coupled vegetation **and** soil-moisture information, sufficiently moisture-sensitive that it is exploited to retrieve soil moisture | Strengthens §5.2: the RVI–moisture confounding claim gains a direct L-band precedent the manuscript currently lacks (its confounding citations are C-band [16,17] and the C-band index test [15]). Does not report a negative RVI–NDVI relation; no novelty threat. **Add** |
| N7 | Kim, Y., Jackson, T., Bindlish, R., Lee, H., Hong, S., "Radar Vegetation Index for Estimating the Vegetation Water Content of Rice and Soybean", *IEEE Geosci. Remote Sens. Lett.* 9 (4) (2012) 564–568; and Kim, Y., et al., "Retrieval of wheat growth parameters with radar vegetation indices", *IEEE Geosci. Remote Sens. Lett.* 11 (2014) 808–812 | https://doi.org/10.1109/LGRS.2011.2174777 (2012 paper; verify at proof stage) ; USDA ARS record for the 2014 paper: https://www.ars.usda.gov/research/publications/publication/?seqNo115=306428 | Ground-scatterometer, full-pol: L-band RVI **rose** with VWC/NDVI/LAI over rice, soybean and wheat (r ≈ 0.98 with VWC for wheat) under non-flooded-mosaic, single-field conditions | Important **contrast** citation: the textbook positive RVI behaviour is full-pol, single-field, scatterometer. It sharpens (does not weaken) the novelty: the negative dual-pol, mosaic-scale, flooded-rice relation is precisely the regime those experiments did not cover. Add one sentence in §1/§5.2 making this contrast explicit |
| N8 | NASA/JPL NISAR / ASF, *Product Specification Document for NISAR Geocoded Polarimetric Covariance Product*, NISAR D-102274 Rev F; and Earthdata collection record for NISAR_L2_GCOV_PROVISIONAL_V1 (DOI 10.5067/NIL2GCOV-P1) | https://cumulus.asf.earthdatacloud.nasa.gov/PUBLIC/DATA/NISAR/NISAR_D-102274_RevF_NASA_SDS_Product_Specification_L2_GCOV_w-esigs.pdf ; https://doi.org/10.5067/NIL2GCOV-P1 | Authoritative GCOV definition: L2 product from L1 RSLC; area-based RTC normalising β⁰→γ⁰; geocoding by area-based adaptive multilooking; diagonal covariance terms are the per-channel γ⁰; Provisional = "partially validated … intended to facilitate data exploration and process studies that do not require rigorous validation" | Supports §2.2 verbatim (see Part 2). Add as the product citation in §2.2 / Data Availability |

**Negative searches (recorded so the audit is reproducible):** no EGUsphere,
ESSOAr or arXiv preprint using actual NISAR data for agriculture was located
(the arXiv hits were NISAR-proxy or non-NISAR); no published or preprint report
of a **negative RVI–NDVI relationship** in rice, wetlands or flooded agriculture
was located — prior art reports positive full-pol RVI–VWC/NDVI relations (N7),
weak dual-pol RVI performance against canopy variables ([15] in the
manuscript), and ratio–moisture mixing at C-band ([16,17]). The negative
dual-pol RVI–NDVI relation at panel scale therefore remains, on this audit,
unreported in the literature — but it should be claimed as "we have located no
prior report", never as proven absence.

## 1.2 Priority-claim verdicts

Every occurrence of "first / among the first / no published study / never" in
`manuscript/manuscript.md` was extracted and checked against §§1.1 and the
existing audit (`docs/LITERATURE.md`, `docs/REFERENCE_SWEEP.md`).

| # | Location | Current text (abridged) | Verdict | Exact replacement wording |
|---|---|---|---|---|
| P1 | Abstract, sentence 1 | "its agricultural value is barely evaluated, and never in an arid, fully irrigated smallholder system" | **Qualify** — "never" is an absolute resting on a search, and N1/N3 show actual-data crop activity exists (S-band report; conference) | "its agricultural value is barely evaluated, and — in the peer-reviewed record we have located — not at all in an arid, fully irrigated smallholder system" |
| P2 | §1, para 1 | "The peer-reviewed record based on actual NISAR data is nevertheless still thin: the most prominent early-product evaluation available at the time of writing is a soil-moisture assessment over United States networks [3]" | **Supported** (audit confirms [3] is the only peer-reviewed actual-data evaluation located; N1 is non-peer-reviewed and S-band, N2–N4 are abstracts) | Keep; optionally append: "actual-data agricultural use so far appears in an institutional S-band report and conference abstracts only" |
| P3 | §1, para 3 | "No published study located by our audit evaluates NISAR — or any L-band time series — against optical greenness in this system, and none benchmarks radar sensors against each other on identical spatial and temporal support" | **Supported as written** — it is already audit-bounded ("located by our audit") and N1–N4 do not do either thing | Keep unchanged |
| P4 | §1, contributions bullet 1 | "a five-site panel evaluation of actual NISAR GCOV backscatter against optical greenness — among the first for any agricultural system, and the first we have located for an arid irrigated smallholder system" | **Supported** — "among the first" + "first we have located" is exactly the defensible form; N1 (S-band, qualitative) and N3 (abstract) do not pre-empt a GCOV L-band panel evaluation | Keep unchanged |
| P5 | §6 Conclusions | "in the first full summer season of NISAR operations" | **Qualify (factual)** — NISAR launched 30 Jul 2025 and Beta products cover Oct 2025–Jan 2026 acquisitions; summer 2026 is the first full summer season **of Provisional GCOV coverage** (Provisional products begin 17 Jun 2026 per ASF), not the first season of operations simpliciter | "in the first full summer season of Provisional NISAR GCOV coverage" |
| P6 | §2.5 / §5.4 (implicit priority-by-omission) | Rice map / calendar described without noting N1's contemporaneous kharif-2026 NISAR crop work | **No change required** | — |

No claim requires **removal**. The two edits are P1 (soften "never") and P5
(factual precision).

## 1.3 Citation–claim mismatches (existing 26 references, title/abstract level)

Bibliographic accuracy was already established by `docs/REFERENCE_SWEEP.md`
(18 verified, 7 corrected, 1 flagged). This pass checked only whether each
reference supports the claim it is attached to.

| Ref | Attached claim | Verdict |
|---|---|---|
| [23] Alkhawaga et al. 2025 (§2.1) | "a governorate reported to contribute about 30% of Egypt's rice production [23]" | **⚠ Probable mismatch — action required.** [23] is a land-use/land-cover *change* assessment for Kafr El-Sheikh (Sci. Rep. 15, 12600); at title/abstract level it is not a source for a governorate share of national rice production. Either re-source the 30% figure to an agricultural-statistics/rice source or delete the number and keep "a rice-heavy old-clay plain". Do not submit with [23] carrying this claim unverified |
| [3] Shi et al. 2026 (§1, §5.2) | "early-product evaluation … soil-moisture assessment" / pooled-vs-within-site lesson | Supported, with a precision note: [3] evaluates the **SME2 soil-moisture product** (Beta + Provisional), not GCOV backscatter. The manuscript never says otherwise, but §5.2's "mirrored here in reverse" analogy should keep the product distinction visible — current wording does. No change |
| [4] Lal et al. 2025 (§1, cited in the [4–8] proxy group) | Grouped under "agricultural preparation … has rested on proxies" | Minor over-grouping: [4] is a soil-moisture *algorithm* validation on ALOS-2, not agricultural preparation for cropland products. The sentence remains true of the group as a whole; optionally move [4] to the soil-moisture clause. Cosmetic only |
| [15] Mandal et al. 2020 (§1, §5.2) | "the dual-pol RVI was already the weakest of several indices tested against canopy variables at C-band" | Supported in substance ([15] proposes DpRVI because plain dual-pol RVI underperforms the other indices against PAI/VWC/biomass). Precision note: the comparator set and the "weakest" ranking concern the indices tested there; wording "weakest of several indices tested" is accurate. No change |
| [10] Ribbes & Le Toan 1999 | Rice mechanism claims | Claim support fine; **author-list discrepancy already flagged in REFERENCE_SWEEP.md** (records list F. Ribbes as sole author) — still unresolved; confirm against publisher PDF before submission (carried over, not a new finding) |
| [1],[2],[5]–[9],[11]–[14],[16]–[22],[24]–[26] | Mission, requirements, UAVSAR/PALSAR/simulated-NISAR proxies, rice physics, inundation, C-band ratio behaviour, Delta classification/phenology/rice-mapping/food-security, rice map, DerSimonian–Laird, water-cloud model | **All supported at title/abstract level.** No mismatch found |

---

# Part 2 — §13 NISAR product verification

## 2.1 Processed-product inventory (catalogues + per-block CSVs)

From `data/derived/catalogues/*_nisar_gcov_provisional.json` and the granule
IDs actually present in `data/derived/per_block_nisar_S*.csv`:

| Site | Collection (all granules) | CRID | Pol. code | Catalogue granules by track | **Processed** granules by track | Processed date range |
|---|---|---|---|---|---|---|
| S0 | NISAR_L2_GCOV_PROVISIONAL_V1 | P05023 (only) | DHDH (only) | 129_A ×10, 007_D ×9, 028_A ×7 = 26 | 26 (same) | 2026-06-23 → 2026-10-21 |
| S1 | NISAR_L2_GCOV_PROVISIONAL_V1 | P05023 | DHDH | 129_A ×10, 007_D ×9, 028_A ×7 = 26 | 26 (same) | 2026-06-23 → 2026-10-21 |
| S2 | NISAR_L2_GCOV_PROVISIONAL_V1 | P05023 | DHDH | **079_D ×10**, 007_D ×9, 028_A ×7 = 26 | **16 only: 007_D ×9, 028_A ×7 (079_D not processed)** | **2026-06-26 → 2026-10-12** |
| S3 | NISAR_L2_GCOV_PROVISIONAL_V1 | P05023 | DHDH | 129_A ×10, 007_D ×9 = **19 (no 028_A in catalogue)** | 19 (same) | 2026-06-23 → 2026-10-21 |
| S4 | NISAR_L2_GCOV_PROVISIONAL_V1 | P05023 | DHDH | 129_A ×10, 007_D ×9, 028_A ×7 = 26 | 26 (same) | 2026-06-23 → 2026-10-21 |

Total processed: 123 granules, every one CRID P05023, polarisation code DHDH
(dual-pol HH/HV, frequency A), product name pattern
`NISAR_L2_PR_GCOV_<cycle>_<track>_<dir>_…_DHDH_A_…_P05023_N_F_J_001`.

**Discrepancies against §2.2 (see also Part 4 table):**
1. §2.2 says the non-primary tracks are "028_A at all five sites; 007_D at the
   four sites where it is not the primary track". In fact **S3 has no 028_A
   granules at all** (catalogue or processed), and **S2's catalogue contains a
   fourth track, 079_D ×10, which was not processed** and is nowhere mentioned.
2. §2.2's "Processed acquisitions span 23 June to 21 October 2026" is true for
   S0/S1/S3/S4 but **S2's processed span is 26 June – 12 October 2026**.

## 2.2 Verification against official documentation

- **CRID P05023 = Provisional V1: CONFIRMED.** ASF NISAR Data User Guide
  (Provisional known-issues page): "These products, processed using the NISAR
  Composite Release ID (CRID) P05023…"; "All released data going forward from
  the PROVISIONAL data release will have a CRID of P05023 or higher, while
  BETA pre-calibration products have lower CRID numbers"; Provisional products
  are available for acquisitions starting **17 June 2026**. Earthdata
  collection record: NISAR_L2_GCOV_PROVISIONAL_V1, DOI 10.5067/NIL2GCOV-P1,
  "Provisional … partially validated".
- **Validated = NISAR_L2_GCOV_V1, CRID P05036: CONFIRMED.** NASA Earthdata
  data release 2026-11-07: "Fully validated Level 0–Level 2 NISAR science
  products (CRID P05036) were released on November 6, 2026", listing the
  "NISAR Validated Geocoded Polarimetric Covariance Product (Version 1)".
  ASF earthaccess doc Table 1 gives the Validated GCOV short name as
  NISAR_L2_GCOV_V1. §3.6's identifiers are correct.
- **§2.2 product description: correct.** GCOV is L2, derived from L1 RSLC,
  area-based RTC β⁰→γ⁰, geocoded (UTM/polar-stereographic) — matching the
  manuscript's "Level-2 Geocoded Covariance (GCOV) products, Provisional V1
  (CRID P05023), dual-polarisation HH/HV, obtained through NASA Earthdata
  (ASF)" and the γ⁰ usage throughout.
- **New citable caveat (from N5):** the documented Provisional phase-calibration
  issue affects coherent cross-terms, **not** the HHHH/HVHV intensity layers
  used here; §5.4's maturity limitation can say so explicitly instead of
  leaving maturity uncertainty wholly unbounded.

## 2.3 All-sites maturity check (extension of the S0 check)

`src/09a_maturity_all_sites.py` (earthaccess, search only, no downloads)
searched NISAR_L2_GCOV_V1 over each site window, 2026-06-01 → 2026-11-30, and
tested every Validated granule against every processed Provisional
track+date per site. Full record: `results/tables/revA_maturity_all_sites.json`.

| Site | Validated granules found | Validated CRID | Validated track+dates | Like-for-like pair? |
|---|---|---|---|---|
| S0 | 10 | P05036 | 007_D 24 Oct, 5/17 Nov; 028_A 26 Oct, 7/19 Nov (×2); 129_A 2/14/26 Nov | **No** |
| S1 | 10 | P05036 | identical pattern to S0 | **No** |
| S2 | 10 | P05036 | 007_D 24 Oct, 5/17 Nov; 028_A 26 Oct, 7/19 Nov (×2); **079_D 29 Oct, 10/22 Nov** | **No** |
| S3 | 6 | P05036 | 007_D 24 Oct, 5/17 Nov; 129_A 2/14/26 Nov (no 028_A Validated granules either) | **No** |
| S4 | 10 | P05036 | identical pattern to S0 | **No** |

**Verdict: NO like-for-like Provisional–Validated pair exists at ANY site.**
Every Validated granule is dated on/after 24 October 2026, after the last
processed Provisional acquisition at every site (21 Oct; 12 Oct at S2). The
S0-only conclusion of §4.7 therefore generalises to all five sites, and §4.7 /
§5.4 can be strengthened from "over the study window (S0 check)" to an
all-sites statement. Nothing to process; nothing flagged for reprocessing.

## 2.4 Linear-vs-dB handling and aggregation/resampling (§2.2, §3.1, §3.2 vs code)

Code path: `src/04_nisar.py` → `src/common.py` → `src/05b_panel_audit.py`.

| Statement | Code reality | Verdict |
|---|---|---|
| γ⁰ HH/HV "average-resampled from the native GCOV grid onto the 50 m analysis grid (EPSG:32636)" (§2.2) | `reproject_to_grid()` uses `rasterio.warp.reproject(..., resampling=Resampling.average)` onto the exact site grid, with a shape/transform assertion | **Correct** |
| Invalid-pixel handling (§13 checklist) | Native HH/HV values that are non-finite or ≤ 0 are set to NaN **before** resampling (`04_nisar.py: a[~isfinite \| a<=0]=nan`); block stats require finite, > 0 in both channels and intersect the common mask | Correct; §2.2/§3.1 do not state the ≤ 0 rule — add half a sentence |
| "summarised per block as medians over the common mask" (§2.2) | Block HH/HV are **medians of the dB values** of the 50 m cells (`aggregate_blocks(to_db(γ⁰))`, default statistic = median), not dB of the median linear γ⁰ | Substantively fine (median is monotone-equivariant only across the transform for the *same* cells — median-of-dB = dB-of-median for a single channel, since dB is monotone; so the two are in fact identical per channel). **No numerical discrepancy**; wording is accurate |
| RVI from linear γ⁰ (§3.2 formula; Fig. 3 caption "computed from linear γ⁰") | `common.rvi_from_linear` = 4·HV/(HH+HV) on linear γ⁰. **But the primary panel RVI in 05b is `rvi_pixel_median`** — the per-pixel RVI computed from linear γ⁰ at 50 m, then block-median (`_fix_valid_frac`: `panel["rvi"] = panel["rvi_pixel_median"]`). The alternative `rvi_from_medians` (RVI from block-median γ⁰) is the sensitivity | **⚠ Wording discrepancy (Part 4, T7):** §3.2 says RVI is "computed per block-date from block-median linear γ⁰", which describes the *sensitivity*, not the primary estimand. §4.3 then frames per-pixel-median RVI as the check ("RVI computed as the median of per-pixel RVI rather than from block-median γ⁰ gives the same sign…") — the primacy is inverted relative to the code. Numerically immaterial at S0 (regional ρ = −0.95 both orders) but the Methods must describe the primary correctly |
| D6 water-cloud inputs | 05b derives `hv_lin/hh_lin = 10^(dB/10)` from the block-median dB values — i.e. linear γ⁰ recovered from medians, internally consistent with the stored panel | Correct; note in §3.3 D6 that W is NDVI and γ⁰ enters in linear units (already implied) |
| Noise-floor handling (§13 checklist) | No explicit NISAR noise-floor (NESZ) subtraction or masking exists in `04_nisar.py` beyond the ≤ 0 / non-finite rule | **Gap to state, not fix:** §2.2 should not imply noise-floor handling; §5.4 may note HV values near −19 dB are used as stored in the Provisional product without an additional noise-floor correction |

---

# Part 3 — §10 SMAP / ERA5 verification

## 3.1 SMAP product and rule — confirmed, with one material nuance

- Header of `data/derived/confounders_smap.csv` and `src/02b_confounders.py`:
  **SPL3SMP_E v006, 9 km EASE-Grid 2.0, NSIDC, via earthaccess HTTP-Range
  subsetting** — matches §2.5 exactly. (The base 36 km SPL3SMP was verified
  in-code to place zero pixel centres in a 20 km window; the enhanced product
  is the only workable one.)
- Rule: `sm_daily = sm_am where available, else sm_pm`, node recorded in
  `sm_node` — matches §2.5's "the daily value is the morning overpass where
  available and the afternoon overpass otherwise". AM = descending, PM =
  ascending, per the CSV header.
- **Pixel-centre counts: CONFIRMED** — `n_pixels_window` (non-zero rows) is
  6, 9, 6, 4, 6 at S0–S4, exactly as §2.5 states ("6, 9, 6, 4 and 6").
- Value construction: **median** of the valid pixel values whose centres fall
  in the window (per site-date-node).

## 3.2 Quality-flag handling — NOT applied (finding)

`valid_sm_stats()` / `site_pixel_stats()` in `src/02b_confounders.py` exclude
only fill values (≤ −900) and non-physical values (> 1 m³/m³). **The SPL3SMP_E
retrieval-quality flag (`retrieval_qual_flag`) and surface-flag fields are
never read** — no quality-flag filtering was applied at any site. Consequences
to state in §2.5/§5.4 (currently unstated):
- retrievals flagged as poor quality, frozen, or over open water / coastal
  mixed pixels enter the site median unfiltered;
- this matters most at **S2 (Damietta)**, whose window includes the Lake
  Manzala shore and aquaculture: standing-water contamination of the 9 km
  pixels is a live caveat for S2's SMAP series, and S2 is also the site whose
  D2 adjustment reverses sign — the two facts should be juxtaposed in §5.4 as
  a *candidate* contributor (not asserted as the cause);
- recommended sentence for §2.5: "SMAP values are medians of the valid
  (non-fill, ≤ 1 m³/m³) pixel values in the window; the product's
  retrieval-quality flags were not applied, so coastal and standing-water
  pixels — present in the S2 window — are retained."

## 3.3 AM-vs-PM sensitivity (light; D2 refit is WP-B's)

Full results: `results/tables/revA_smap_ampm.json`. Method: the D2-style
site-date covariate was rebuilt on each site's primary-track NISAR dates as
AM-only and PM-only series; seasonal means and the correlation with the
regional (crop-panel-median) HH series were compared. **Structural finding
first:** SMAP AM and PM are available on largely disjoint days (2–3-day
revisit), and on the actual NISAR dates the AM-preferred rule resolves very
unevenly:

| Site | NISAR dates with AM | with PM | `sm_daily` on NISAR dates is… | Full-season daily mean AM | PM | AM−PM |
|---|---|---|---|---|---|---|
| S0 | 0 / 10 | 5 / 10 | **PM only** (other 5 dates: no SMAP at all) | 0.144 | 0.119 | +0.025 |
| S1 | 0 / 10 | 6 / 10 | **PM only** | 0.147 | 0.128 | +0.019 |
| S2 | 4 / 9 | 5 / 9 | mixed AM+PM (all 9 dates covered) | 0.178 | 0.165 | +0.013 |
| S3 | 6 / 10 | 6 / 10 (same 6 dates) | **AM only** | 0.140 | 0.115 | +0.026 (paired, same dates: **+0.048**) |
| S4 | 0 / 10 | 4 / 10 | **PM only** | 0.043 | 0.044 | −0.001 |

- **Seasonal-mean effect:** AM series run wetter than PM by +0.013 to
  +0.026 m³/m³ (unpaired full-season means) at S0–S3 and ≈ 0 at S4; at S3,
  where both nodes exist on the same NISAR dates, the paired AM−PM difference
  is **+0.048 m³/m³** — large relative to the site means (~0.12–0.17). The
  node choice is therefore **not** a negligible perturbation of the covariate.
- **SMAP–HH regional correlation effect:** computable only on 4–9 dates per
  site and unstable by construction. AM-only vs PM-only Spearman ρ against
  regional HH: S2 −0.40 (AM, n=4) vs −0.70 (PM, n=5), daily −0.67 (n=9);
  S3 −0.14 (AM, n=6) vs −0.26 (PM, n=6), daily = AM series; S0/S1/S4 have
  **no AM dates at all**, so their "AM-preferred" D2 covariate is in practice
  a PM series (ρ = −0.30, −0.49, +1.00 on n = 5, 6, 4 — the S4 value is a
  4-point artefact and must not be interpreted).
- **Interpretation for the revision:** (i) §2.5's AM-preferred description is
  literally correct as a rule but materially misleading as a description of
  what entered D2 — at three of five sites the realised covariate is PM-only,
  at one AM-only, at one mixed; this must be disclosed (suggested wording in
  Part 4, T9). (ii) Any AM/PM sensitivity of the D2 attenuation itself cannot
  be read off these 4–9-point correlations; it requires the WP-B D2 refit
  with node-specific covariates, and WP-B should note that an "AM-only D2" is
  **not estimable at S0, S1 or S4** on NISAR dates (zero AM coverage), so the
  honest sensitivity is PM-only vs AM-preferred where both exist (S2, S3).

## 3.4 ERA5 — confirmed; wording matches; caveat status

- Header of `data/derived/confounders_era5.csv`: "ERA5 daily
  precipitation_sum and 2 m temperature via the Open-Meteo Archive API
  (archive-api.open-meteo.com; ERA5 0.25 deg, site-centre point)". Code route
  (`build_era5`) requests daily aggregates at the site-centre lat/lon only —
  a **point series, not a window average**.
- §2.5 wording: "Weather covariates are ERA5 daily precipitation (summed over
  the 12 days preceding each acquisition) and 2 m temperature, obtained via
  the Open-Meteo Archive route" — **matches**, except it does not say
  "site-centre point" or "0.25°". Add those two qualifiers (Part 4, T10).
- Precipitation-interpretation caveat: **present and correct** — §2.5 states
  precipitation "is a background covariate, not a measure of water input" in
  this fully irrigated system, and §2.1 notes summer rainfall is negligible.
  Season-total precipitation in the file is ≈ 0 mm at all sites, consistent
  with that framing. No change beyond the point/0.25° qualifier. Note the D2
  code drops `precip12` from a site's adjusted fit when it has no
  within-season variation — consistent with §3.3's disclosure.

---

# Part 4 — §15 Temporal / consistency audit

## 4.1 The flooding window — definitive resolution

**Three different windows are currently in play:**

1. **Operative (code) window — `src/05b_panel_audit.py::d3_flooding`:**
   acquisitions with `date_radar ≤ 2026-07-15`. Justification in the docstring:
   Cyran planting 15 May, flooding/transplant period May–Jun, ±15-day
   tolerance → observable window closes 15 Jul. (Note: this is *not* the
   window the phenology CSV's own comment implies — see point 3.)
2. **Caption window (Fig. 2):** "planting 15 May ± 15 days" = 30 Apr – 30 May,
   which contains **zero** NISAR acquisitions — contradicting the caption's own
   next clause, "only the earliest acquisitions fall inside it".
3. **Phenology-file window:** `data/derived/phenology_calendar_cyran2025.csv`
   header comment states "D3 flooding window = [plant − tolerance,
   plant + tolerance] unless the frozen plan states otherwise" — i.e. the
   caption's window. The frozen code states otherwise (window 1), but neither
   the CSV comment nor the caption was updated. **This file comment is the
   root of the inconsistency.**

**Actual in-window acquisitions under the operative definition**
(from `results/tables/d_tests_*.json`, `D3_flooding_window.window_dates`):

| Site | window_dates (in-window) | n rice-dominant blocks | D3 in−out HH excess |
|---|---|---|---|
| S0 | 2026-06-23, 2026-07-05 | 690 | −1.59 dB |
| S1 | 2026-06-23, 2026-07-05 | 211 | −1.08 dB |
| S2 | 2026-06-26, 2026-07-08 | 108 | −1.30 dB |
| S3 | 2026-06-23, 2026-07-05 | 23 | −0.84 dB |
| S4 | 2026-06-23, 2026-07-05 | 56 | +0.53 dB |
| Pooled | 2026-06-23, 2026-06-26, 2026-07-05, 2026-07-08 | 885 | −1.27 dB |

So: **two acquisitions per site fall inside the operative window**; flooding
*begins* before the first acquisition (planting/flooding from 15 May, first
acquisition 23/26 Jun) — the window's **start is left-censored**, but the
window is **not** entirely before the first acquisition, and §4.1's sentence
"the rice-flooding window … precedes the first acquisition at every site" is
**false** under the operative definition and contradicts the Fig. 2 caption's
"only the earliest acquisitions fall inside it" (which is true under the
operative definition).

**What Fig. 2 actually draws:** `manuscript/figures/make_figures_tables.py::fig2()`
reads `window_dates` from the d_tests JSON and shades from (first acquisition
− 3 days) to (last in-window date + 6 days) — i.e. the figure **already draws
the operative window's observed portion** (≈ 20 Jun – 11 Jul at 129_A sites;
≈ 23 Jun – 14 Jul at S2). The drawing is correct; only the caption is wrong.

**Resolution (operative window is the code's; text/caption/CSV-comment must
move to it):**

- **Operative window:** the Cyran flooding/transplant period as implemented —
  flooding from planting (15 May) through 15 July 2026, i.e. NISAR
  acquisitions on/before 2026-07-15; ±15-day shifts close 30 Jun / 30 Jul.
  Its start (15 May) precedes the first acquisition (23 Jun; 26 Jun at S2):
  left-censored start. Two acquisitions per site fall inside it.
- **Required figure change:** none to the shading geometry. Optionally extend
  the shaded band's left edge is impossible (x-axis starts at the first
  acquisition); add "(shaded from the first acquisition; the window itself
  opens 15 May, before the record begins)" via the caption only. **Do not**
  redraw the band to 30 Apr–30 May.
- **Required file change (outside the manuscript):** correct the header
  comment in `data/derived/phenology_calendar_cyran2025.csv` in the
  coordinator's commit — replace "[plant − tolerance, plant + tolerance]"
  with the operative rule (flooding/transplant period from planting through
  15 Jul for the 2026 season; coordinator to action, WP-A does not edit
  derived data files).

**Exact corrected wording:**

(i) **Fig. 2 caption** — replace "The shaded band marks the D3 rice-flooding
window of the Cyran et al. [20] calendar (planting 15 May ± 15 days); flooding
precedes the first acquisition, so the window is left-censored and only the
earliest acquisitions fall inside it." with:
> "The shaded band marks the observed portion of the D3 rice-flooding window
> (Cyran et al. [20] calendar: flooding/transplanting from planting on 15 May
> through 15 July). The window opens before the first acquisition, so its
> start is left-censored; the two earliest acquisitions at each site
> (23 June and 5 July; 26 June and 8 July at S2) fall inside it."

(ii) **§3.3 D3 bullet** — append after "…inside the Cyran-calendar flooding
window is contrasted with outside it":
> "The operative window is the flooding/transplant period from planting
> (15 May) through 15 July 2026, so window membership for an acquisition is
> date ≤ 15 July; the ±15-day shifts close the window on 30 June and
> 30 July respectively."

(iii) **§4.1 final sentence** — replace "The rice-flooding window of the
reference calendar precedes the first acquisition at every site, so the
earliest observations already fall after transplanting (Fig. 2)." with:
> "The rice-flooding window of the reference calendar opens at planting
> (15 May), before the first acquisition at every site, so its start is
> unobserved; the two earliest acquisitions at each site still fall inside
> the window (through 15 July), by which time transplanting is complete
> (Fig. 2)."

(iv) **§4.4 / §5.4 left-censoring statements** — §4.4's "(left-censored
flooding window)" and Table 3's "(bounded consistency only; left-censored)"
are correct in kind; make them precise by replacing, in §5.4's "One season,
left-censored" bullet, "rice planting and flooding (from 15 May) precede the
first acquisition (23 June), so early flooding dynamics are unobserved" with:
> "rice planting and the start of flooding (from 15 May) precede the first
> acquisition (23 June), so the opening of the flooding window is
> unobserved (left-censored start) and D3 rests on the two in-window
> acquisitions per site; early flooding dynamics before 23 June are
> unobserved".

## 4.2 "Strongest channel / association" statements vs Table 2

Table 2 RE ρ: S0 HH 0.802 / HV 0.590 / RVI −0.717; S1 HH 0.703 / HV 0.571;
S2 HH 0.457 / HV 0.521; S3 HH 0.826 / HV 0.652; S4 HH 0.675 / HV 0.773;
pooled HH 0.713 / HV 0.631.

| # | Location | Statement | Verdict |
|---|---|---|---|
| C1 | Abstract | at Menoufia "HV was the strongest channel" | **True locally** (S4: HV 0.773 > HH 0.675, and > |RVI| 0.677). Keep — it is scoped to S4 |
| C2 | §4.2 | "the ordering reverses at low-rice S4, where HV (0.77) **is the strongest channel in the study** and HH falls to 0.67" | **⚠ FALSE as written.** S4 HV 0.773 is the strongest **HV** estimate in the study, but it is not the strongest channel estimate: S3 HH = 0.826 and S0 HH = 0.802 both exceed it. Correct to: "where HV (0.77) — the strongest HV estimate in the study — exceeds HH (0.67)" |
| C3 | §4.2 | "HH exceeds HV at S0, S1 and S3 (0.80 vs 0.59; 0.70 vs 0.57; 0.83 vs 0.65), the channels are comparable at S2 (0.46 vs 0.52)" | Numbers correct; at S2 HV in fact exceeds HH by 0.064 — "comparable" is defensible but hides a reversal. Suggest: "at S2 the ordering already reverses weakly (HH 0.46 vs HV 0.52)" |
| C4 | §4.2 | "Random-effects site estimates for HV range from 0.52 (S2) to 0.77 (S4); for HH from 0.46 (S2) to 0.83 (S3)" | Correct |
| C5 | §4.3 | S4 RVI "+0.68 … as strongly positive as the rice sites' are negative" | Correct in kind (rice sites −0.23…−0.72; S0 −0.72 is marginally stronger in magnitude). Acceptable rhetoric; optionally "nearly as strongly" |
| C6 | §5.1 / §6 | "at the low-rice Menoufia site … HV leads" / §6 "where HV was the strongest channel" | True locally (as C1). Keep |
| C7 | §4.6 | "Adding the confounders (D − C) is the largest single improvement in the ladder" | Correct vs Table 5 (ΔR² +0.167/+0.150 vs C−A −0.017/+0.060) |

## 4.3 Date ranges, matching gaps, sample sizes

- **Matching (§2.3): CONFIRMED exactly.** `matching_gaps_summary.json`:
  49/49 primary-track radar dates matched (10+10+9+10+10), median |gap| = 1 d
  at every site, max = 2 d (S2, S3), S0/S1/S4 max = 1 d. "49 of 49 … at most
  2 days (median 1)" is correct.
- **Sample sizes: CONFIRMED.** Table 1 / §3.1 block counts 1,468 / 318 /
  1,188 / 1,488 / 1,286 = 5,748 blocks and 14,680 / 3,180 / 10,692 / 14,880 /
  12,860 = 56,292 block-dates match `panel_audit_*.json`
  (`blocks_primary_panel_ge4dates`, `block_dates_primary`) exactly. Table 2's
  per-variable analysed block counts (e.g. S0 RVI 1,457; S3 HH 1,485) match
  the audit JSON E1 counts and are correctly explained in §3.1 as
  constant/incomplete-series exclusions. Abstract's "5,748 eligible crop
  blocks; 9–10 acquisitions per site" is correct.
- **Date ranges:** §2.2's span is wrong for S2 only (see Part 2.1, item 2).
  §4.1's S0 trajectory numbers (HH −8.8 → −4.5 → −8.6 dB; HV −18.9 → −15.7;
  NDVI peak 0.48 on 10 Aug; HH−HV 10.2 → 11.2 → 9.3 dB; RVI 0.36 → 0.26 →
  0.43) and the S4 growth contrast (HV +3.5 vs HH +1.0 dB) were re-derived
  from `regional_db_*.csv` and are **correct**.
- **§3.6/§4.7 maturity statements:** correct for S0 and now verified for all
  sites (Part 2.3); §4.7's "the ten Validated granules over S0 in
  October–November 2026 begin on 24 October" is confirmed verbatim by the
  all-sites search.

## 4.4 Discrepancy table (location → current text → problem → corrected text)

| ID | Location | Current text | Problem | Corrected text / action |
|---|---|---|---|---|
| T1 | Fig. 2 caption | "(planting 15 May ± 15 days); flooding precedes the first acquisition, so the window is left-censored and only the earliest acquisitions fall inside it" | Window stated (30 Apr–30 May) contains no acquisitions and contradicts the caption's own last clause and the code (≤ 15 Jul) | Replacement in §4.1(i) above |
| T2 | §4.1, last sentence | "The rice-flooding window … precedes the first acquisition at every site, so the earliest observations already fall after transplanting" | False under the operative window; contradicts Fig. 2 caption | Replacement in §4.1(iii) above |
| T3 | §3.3, D3 bullet | "inside the Cyran-calendar flooding window" (window never dated) | Operative window undated in the manuscript; readers cannot reproduce membership | Append the dating sentence in §4.1(ii) above |
| T4 | §5.4, "One season, left-censored" bullet | "rice planting and flooding (from 15 May) precede the first acquisition (23 June), so early flooding dynamics are unobserved" | Implies the whole window is unobserved; two in-window acquisitions per site exist | Replacement in §4.1(iv) above |
| T5 | §4.2 | "HV (0.77) is the strongest channel in the study" | S3 HH 0.826 and S0 HH 0.802 are stronger (see C2) | "HV (0.77) — the strongest HV estimate in the study — exceeds HH (0.67)" |
| T6 | §2.2 | "the remaining processed tracks (028_A at all five sites; 007_D at the four sites where it is not the primary track)" | S3 has no 028_A; S2's catalogue also contains unprocessed 079_D ×10, unmentioned | "the remaining processed tracks (028_A at S0, S1, S2 and S4 — no 028_A granule covers the S3 window; 007_D at the four sites where it is not the primary track) are retained for sensitivity analyses only. A further catalogue track at S2 (079_D) was not processed." |
| T7 | §3.2 (+ §4.3 framing) | RVI "computed per block-date from block-median linear γ⁰"; §4.3 treats per-pixel-median RVI as the alternative | Primacy inverted vs code: primary RVI is the block median of per-pixel RVI (from linear γ⁰); RVI-from-medians is the sensitivity | §3.2: "…and the dual-pol radar vegetation index, computed per pixel from linear γ⁰ and summarised per block-date as the median of the per-pixel values, RVI = 4σ°_HV/(σ°_HH+σ°_HV); RVI computed instead from block-median γ⁰ is reported as an aggregation-order sensitivity (Section 4.3)." §4.3: swap "rather than" framing accordingly |
| T8 | §2.2 | "Processed acquisitions span 23 June to 21 October 2026" | S2 processed span is 26 Jun – 12 Oct | "Processed acquisitions span 23 June to 21 October 2026 (26 June to 12 October at S2)" |
| T9 | §2.5 | "the daily value is the morning overpass where available and the afternoon overpass otherwise" | True as a rule, misleading as realised: on NISAR dates the covariate is PM-only at S0/S1/S4, AM-only at S3, mixed at S2; AM−PM seasonal offset up to +0.048 m³/m³ paired (S3); no SMAP quality flags applied | Append: "On the NISAR acquisition dates themselves this rule yields afternoon-overpass values at S0, S1 and S4, morning values at S3, and a mixture at S2, because the two overpasses fall on largely disjoint days. SMAP retrieval-quality flags were not applied; values are medians of valid (non-fill) pixel values." |
| T10 | §2.5 | ERA5 "obtained via the Open-Meteo Archive route" | Omits that it is a 0.25° site-centre **point** series | "…obtained via the Open-Meteo Archive route as a site-centre point series (ERA5 0.25°); it is not a window average" |
| T11 | Abstract | "never in an arid, fully irrigated smallholder system" | Absolute priority claim (see P1) | Replacement in P1 above |
| T12 | §6 | "the first full summer season of NISAR operations" | NISAR operated from Jul 2025; Beta products predate summer 2026 (see P5) | "the first full summer season of Provisional NISAR GCOV coverage" |
| T13 | §2.1 | "contribute about 30% of Egypt's rice production [23]" | [23] does not support this figure at title/abstract level (see §1.3) | Re-source or delete the "about 30%" figure |
| T14 | §4.2 | "the channels are comparable at S2 (0.46 vs 0.52)" | Hides a weak reversal (HV > HH) | "at S2 the ordering already reverses weakly (HH 0.46 vs HV 0.52)" (optional but recommended) |

*End of Work Package A. Items for other work packages: WP-B owns any D2 refit
with node-specific SMAP covariates (note the AM-only D2 is not estimable at
S0/S1/S4 — §3.3 above); the phenology-CSV header comment ( §4.1) and all
manuscript text edits are for the coordinator's central commit.*
