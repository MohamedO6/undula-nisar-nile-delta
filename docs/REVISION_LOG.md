# Revision Log — Q1 Revision of 2026-12-01

Maps each of Mohamed's 18 revision sections
(`docs/REVISION_INSTRUCTIONS_2026-12-01.md`; his §18 is truncated
mid-bullet in the original and was completed in the spirit of
§§1–17) to what was done, where it landed in the manuscript /
supplement, and what was not feasible, with the reason. Work-package
reports: `docs/REVISION_WPA.md` (audits), `docs/REVISION_WPB.md`
(statistics), `docs/REVISION_WPC.md` (crop/sites/masks),
`docs/REVISION_WPD.md` (ML). New code: `src/09a_maturity_all_sites.py`,
`src/09b_statistics.py`, `src/09c_revision_wpc.py`,
`src/09d_ml_ladder.py`. New results carry the `revA_`–`revD_` prefix;
no frozen result file was edited. All new analyses are labelled post
hoc / exploratory / sensitivity in text, tables and supplement; the
frozen decision criteria and their application are unchanged.

| § | Instruction | Done | Landed |
|---|---|---|---|
| 1 | Reposition on RVI–NDVI divergence; Delta as case study; NISAR-data novelty ≠ L-band physics | Yes | New §1 (broader problem first; explicit novelty sentence); Abstract rewritten; §5.1 synthesis unchanged in substance |
| 2 | Retitle | Yes — Mohamed's suggested title adopted verbatim: "When Radar Greenness Diverges from Optical Greenness: Early NISAR L-Band Observations over Irrigated Croplands in the Nile Delta" (evidence supports it: divergence is the headline result; no causal implication). Alternative not needed | Title in manuscript, supplement, highlights, cover letter |
| 3 | Literature & novelty audit | Yes (WP-A). No peer-reviewed paper or preprint using actual NISAR data for agriculture found beyond cited Shi et al.; negative dual-pol RVI–NDVI unreported in located literature. 5 references added (GCOV spec, Kim 2012, Bhogapurapu 2022, IIRS 2026 S-band report, ASF known-issues). Priority claims qualified (Abstract "never" → "in the peer-reviewed record we have located"; §6 → "first full summer season of Provisional NISAR GCOV coverage"). **Ref [23] did not support the "≈30% of Egypt's rice" claim — figure deleted, reference dropped** | §1, §2.2, §5.2, §5.4, Abstract, §6; report `docs/REVISION_WPA.md` |
| 4 | Crop validation / 2026 rice layer | Partially — see "Not feasible" below. No newer Delta crop map exists (WaPOR layers not distributed as rasters; WorldCereal still 2021). A rule-based 2026 proxy (S1 flooding + S2 phenology, NISAR excluded, calibrated on S0/S1 only) was built and is **weak** (pooled AUC 0.69, Spearman 0.33; S4 ρ = 0.03) → not used to relabel any block. D1 repeated under alternative thresholds (contrast −0.52/−0.53 vs frozen −0.525) and a rotation/classification-error simulation (negative in 200/200 draws at 10/20/30%): conclusions stand, restricted to historical 2023 gradients | §5.4 limitation; Supplementary Table S31 |
| 5 | Statistical inference / dependence | Yes (WP-B). Moran's I 0.24–0.51 (all p = 0.001); semivariogram practical range ≈4–6 km; 2 km bootstrap defended (1→2 km widens CIs 1.3–1.6×, 2→4 km a further 1.3–1.9×, no sign changes); LODO max \|Δρ\| = 0.099, no sign flips; nominal/temporal/spatial/combined ESS tabled (combined ≈10× below nominal); Fisher-z methods note incl. ties/constant/extremes (23 \|ρ\|≥0.999 exclusions, 0 constant-series) | §3.2 (two new paragraphs), §4.2; Tables S20–S23 |
| 6 | Meta-analysis estimators | Yes (WP-B). Pooled ρ identical to 3 dp under DL/REML/Paule–Mandel; RVI τ² DL 0.84 vs REML/PM 0.49; Hartung–Knapp wider (HH [0.51, 0.84]); prediction intervals reported (HH [−0.09, 0.95]; RVI spans the scale → pooled RVI not transportable). LOSO retained | §4.2 robustness paragraph; Table S24 |
| 7 | RVI–rice continuous gradient | Yes (WP-B). Site-FE quadratic fit: ρ = −0.22 [−0.28, −0.16] at rice 0, −0.41 at 0.5, −0.54 [−0.64, −0.39] at 1.0; curvature unresolved. Within-site −0.40 z vs between-site −1.67 z; **≈57% of the pooled stratum contrast is between-site composition** — now stated as a qualification wherever the gradient is summarised. LOSO contrast stable (0.26–0.48); equal-site-weight fit reported | §4.3 new paragraph; Abstract; Table S25 |
| 8 | Beheira/Menoufia contrasts | Yes (WP-C, exploratory). S3 soil-geography split does **not** explain S3 (west reclaimed −0.65 vs east old-alluvial −0.67) → §5.1 revised toward a site-wide irrigation/moisture-regime hypothesis, labelled as such. SoilGrids centres: S3 sandiest (sand 39.3%, clay 29.9%), S4 most clay-rich (37.2%); S4's 56 rice-dominant blocks are ordinary cropland (89% WorldCover cropland, window NE) | §5.1 rewritten paragraph; Table S32 |
| 9 | Covariate ladder for D2 | Yes (WP-B) — **headline qualification**. SMAP-only attenuation: S0 0.30, S1 0.09, pooled 0.03; the weather step (temperature) drives most of the rest; full ladder pooled 0.44 vs frozen 0.028 — the frozen pooled attenuation is **not robust to one covariate** and is no longer described as stably near zero. S2 specification-unstable both ways (−1.66 → +0.87); S4 ratios non-interpretable at every step. Unique site-date N = 49 (SMAP on 4–9 of 9–10 dates/site). VIFs tabled (DOY 5.35; SMAP–DOY r = −0.76). Bootstrap: 1,000 reps infeasible (≈10–12 s/rep/site, ≈41 s pooled); achieved 24–202 with checkpoint widths plateauing by ≈25–50 reps (convergence demonstrated per the §9 fallback). Frozen decision-table application unchanged | §3.3 (site-date N), §4.4 new ladder paragraph, §5.1, §5.4, §6, Abstract, cover letter; Table S26 |
| 10 | SMAP/ERA5 interpretation | Yes (WP-A). SMAP retrieval-quality flags were **never applied** (only fill/>1 filtering) — now disclosed with the S2 standing-water/coastal caveat. On NISAR dates the "AM-preferred" covariate is effectively PM-only at S0/S1/S4, AM-only at S3, mixed at S2 — disclosed; an AM-only D2 is not estimable at S0/S1/S4 (zero AM retrievals on NISAR dates), so no AM/PM D2 sensitivity was run (reason recorded here). ERA5 wording corrected to "site-centre point series (0.25°), not a window average" | §2.5; §5.4 |
| 11 | Sentinel-1 benchmark | Yes (WP-C). Tolerance sensitivity: 28/30 cells identical at ±2/±4/±7 d (tolerance never binds; realised gaps ≤ 2 d); S3 all-dates swings −0.019/+0.042/+0.245 → quoted only with that range. NISAR↔S1 paired separations median 1–3 d, never same day. Primary estimable at 2/5 sites stated; null framed as "no demonstrated advantage under this design" | §3.4, §4.5 new paragraph; Tables S27–S28 |
| 12 | ML ladder A–H | Yes (WP-D). **F − D (headline): ridge ΔRMSE −0.0002 (ΔR² +0.004) — a null; HGB −0.0024 (ΔR² +0.031), site-inconsistent (reverses at S1).** Environmental covariates carry the ladder (D − A +0.15/+0.18). Env-only matches S1-only under HGB; DOY-only reaches R² 0.24 (HGB). Anomaly target is **retrospective** (full-season centring) — now labelled in §3.5, §4.6, Fig. 6 and Table 5 captions. Secondary spatial scheme leaks through shared dates (106/106 site-dates in every fold) — caveated. Frame gap explained (all tracks + no eligibility filter: 139,662 rows / 6,788 blocks vs 56,292 / 5,748); exact duplication is zero; 96.3% of difference pairs cross tracks. Primary-track sensitivity: F − D shrinks to −0.0002/−0.0003. Temporal holdout: no contrary evidence. Machinery check: step F reproduces frozen D to machine precision | §3.5, §4.6 new paragraph + captions; Tables S33–S35 |
| 13 | NISAR product quality/maturity | Yes (WP-A). All 123 processed granules verified: NISAR_L2_GCOV_PROVISIONAL_V1, CRID P05023 only, DHDH only. **No like-for-like Validated pair at ANY site** (46 Validated granules, all ≥ 24 Oct 2026) — §4.7 generalised from S0 to all sites. Provisional phase-calibration known issue does not affect the HHHH/HVHV intensity layers used (citable ASF source added). ≤0/non-finite masking rule and absence of noise-floor correction now stated | §2.2, §3.6, §4.7, §5.4; Table S36 |
| 14 | Resolution & masks | Yes (WP-C). RVI primacy corrected (pixel-median is primary; of-medians Δ ≤ 0.074, no sign changes, all sites). Eligibility 40/60% immaterial (≤0.014; D1 contrast ≤0.02). Retained-vs-excluded tabled; **S1's retained blocks are rice-heavy (0.62 vs 0.26)** — caveat added. WorldCover-2021 static-mask caveat quantified (26–33% of panel blocks carry ≥10% built-up/water). 250 m: **not feasible** (see below) | §3.1, §3.2, §4.3, §5.4; Tables S29–S30 |
| 15 | Temporal definitions & consistency | Yes (WP-A). **Flooding window resolved**: operative window is the frozen code's (flooding/transplant 15 May → 15 Jul 2026; membership = date ≤ 15 Jul). Fig. 2 shading already drew it correctly; the caption's "15 May ± 15 days" was wrong (zero acquisitions inside) and is replaced. §4.1's "window precedes the first acquisition" was false — two acquisitions per site fall inside; only the start is left-censored. §2.2 corrected (S3 has no 028_A; S2 catalogue holds unprocessed 079_D ×10; S2 span 26 Jun–12 Oct). §4.2 "strongest channel in the study" corrected to "strongest HV estimate". Matching (49/49, median 1 d, max 2 d) and Table 1/2 sizes verified exact. Phenology CSV header comment (source of the ±15 d error) corrected | Fig. 2 caption, §2.2, §3.3, §4.1, §4.2, §4.4, §5.4; `data/derived/phenology_calendar_cyran2025.csv` (comment only) |
| 16 | Claims & interpretation language | Yes. Combined-adjustment vs SMAP-only distinguished in Abstract, §4.4, §5.1, §6, cover letter, highlights. Pooled no-row outcome restated wherever the mechanism is summarised. NDVI-as-comparator, S4 = low-rice, single-season/Provisional scope, no Delta-wide generalisation — all preserved; pooled RVI prediction-interval caution added | Throughout |
| 17 | Abstract | Yes — rewritten to the 7-point structure (problem/gap → NISAR evaluation need → design → RVI divergence → dependence-aware/site-specific findings incl. ladder qualification → S1/ML benchmarks → bounded implication). 265 words (was 252, with substantially less numerical clutter); historical rice map identified; single-season + Provisional scope stated; SMAP-only vs combined adjustment distinguished | Abstract |
| 18 | Introduction | Yes — broader problem first (radar indices are not greenness measurements; irrigated systems as the divergence regime), precise gap, irrigated deltas justified as test beds (canopy calendar comparable, water regime varies), repetition trimmed, contributions and scope statements retained. (Mohamed's §18 text is truncated mid-bullet; completed in the spirit of §§1–17.) | §1 |

## Not feasible, with reasons

- **250 m block recompute** — retained products store 500 m block
  medians only; a 250 m repeat requires re-running steps 02–04
  end-to-end (113 NISAR granule-site instances plus full Sentinel-1/2
  re-streaming, incl. the credentialed route). A multi-hour-to-day
  reprocessing campaign, not a revision-stage computation. The 500 m
  conclusions already carry 1 km/2 km aggregation support (Table S19)
  and the aggregation-order bound (Table S29). (§14)
- **1,000–2,000-replicate D2 bootstrap** — one replicate is two
  MixedLM fits (≈10–12 s/site, ≈41 s pooled); the target implies
  ≈3–23 h per scope. Ran time-boxed replicates (24–202) with
  checkpoint widths plateauing by ≈25–50 reps — the convergence
  demonstration §9 explicitly allows as the fallback. (§9)
- **AM-only D2 sensitivity** — AM SMAP retrievals exist on zero NISAR
  dates at S0, S1 and S4, so the variant is not estimable there; the
  realised node composition is disclosed instead (§2.5, §5.4). (§10)
- **Contemporary (2026) crop map** — none exists for the Delta, and
  the rule-based proxy built for this revision is too weak (AUC
  0.69) and partly circular (its NDVI-peak feature) to relabel
  blocks. Conclusions are restricted to historical 2023 rice-share
  gradients, as instructed. (§4)
- **Like-for-like Validated rerun** — no Provisional↔Validated
  track+date pair exists at any site for summer 2026 (all Validated
  granules ≥ 24 Oct 2026). Nothing to rerun; the limitation is
  sharpened instead (§4.7, Table S36). (§13)
- **Within-window SoilGrids grids for S3/S4** — the SoilGrids REST
  API was intermittently unreachable; centre values for S2–S4 were
  obtained, S0's centre is a no-data pixel and S1 timed out. Centre
  values are reported with that limitation; no within-window soil
  gradient is claimed. (§8)

## Verification

- Rebuilt via `manuscript/build_manuscript.py` /
  `build_supplement.py`: 28 m:oMath elements, 11 display equations,
  6 figures, 5 main tables, 30 cited references; supplement now
  37 tables (S1–S19, S14b, S20–S36). Total 13,073 words (docx,
  incl. tables); abstract 265 words.
- Fresh numbers audit of all new claims: 24/24 programmatic checks
  PASS (`docs/NUMBERS_AUDIT.md`, revision appendix). One WP prose
  error found and corrected in the manuscript: Fisher-z exclusions
  are 23 block-variables (results file), not 22 (WP-B prose).
- Tests: 64/64 pass (55 pre-existing + 9 new in
  `tests/test_revision_round.py` asserting the revision files'
  recorded machinery checks and headline invariants).
- Nothing was submitted anywhere; the journal decision remains
  Mohamed's/the team's.
