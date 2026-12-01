# Adversarial Re-Review of the Manuscript Draft — Round 1

**Scope.** A fresh hostile-but-fair review of the actual draft (`manuscript/manuscript.md` / `.docx`, commit `fee50d0`) by the four personas of `docs/REVIEWER_AUDIT.md` (SAR physicist, statistician, Delta agronomist, journal editor), hunting for what a real reviewer would attack in *this text*: misstated methods, numbers without provenance, internal contradictions, over- or under-claiming, and Discussion statements stronger than the frozen decision-table outcome allows. Every number in the draft was separately audited against the frozen results files — see `docs/NUMBERS_AUDIT.md` (100% of results claims verified; zero numerical mismatches; no results file was edited).

**Outcome.** 3 Critical, 10 Major, 10 Minor findings. All Critical and Major findings are fixed in the rebuilt draft; 9 of 10 Minor findings are fixed, one is mitigated via the supplement with the reason recorded. Items that would require new computation are listed as deferred, with reasons — none was silently dropped.

---

## Critical

### R1-C1 (Statistician) — Paired-benchmark bootstrap replicate counts are misstated
§3.4, the Table 4 caption and the Fig. 5 caption all describe the paired Fisher-z bootstrap as "2,000 replicates". The frozen code (`src/05b_panel_audit.py`, `src/05c_pooled_analysis.py`) uses **1,000 replicates for every per-site interval** and 2,000 only for the pooled interval. The repository is public: a reviewer re-running it would find the discrepancy and question every other methods statement.
**Fix applied:** §3.4, Table 4 caption and Fig. 5 caption now read "1,000 replicates per site; 2,000 for the pooled interval".

### R1-C2 (Statistician) — Table 4's "Paired block-dates" column is mislabelled
The column's values are the row count of the paired analysis frame (`len(m)` in `src/05c_pooled_analysis.py`): the inner merge of the NISAR and Sentinel-1 panels on block and matched optical date, in which several Sentinel-1 acquisitions can share one optical date. They therefore exceed blocks × NISAR dates (S3 all-dates: 14,880 rows for 722 blocks × ≤10 NISAR dates) and at S2/S3 coincide numerically with the sites' total panel block-dates — inviting the charge that the column is erroneous.
**Fix applied:** the column is renamed "Paired block-date rows" (Table 4 CSV and caption), and the caption now defines it exactly: rows of the paired frame after merging on block and matched optical date, one row per Sentinel-1 acquisition matched to that date, so the count can exceed the number of NISAR block-dates. §3.4 wording aligned.

### R1-C3 (Agronomist/Editor) — §2.1 contradicts §4.3 on S3's rice share
§2.1 described S3 as being "at an intermediate rice share"; its window rice share (0.068) is the **lowest** of the five sites, as §4.3 correctly states. A factual internal contradiction in the site descriptions.
**Fix applied:** §2.1 now reads "at the lowest window rice share of the five sites (0.068)".

## Major

### R1-M1 (Agronomist/Editor) — "About 30% of Egypt's rice production" carried no citation
§2.1's Kafr El Sheikh production share was the draft's only unsourced quantitative claim (numbers audit). The figure traces through `docs/SITES_AND_DESIGN.md` to Alkhawaga et al. (2025); in this round the source was fetched and verified live: *Assessment of land use/land cover changes for Kafr El-Sheikh governorate, Egypt, utilizing remote sensing*, Sci. Rep. 15, 12600 (2025), DOI 10.1038/s41598-025-96601-7, which states the governorate "contributes approximately 30% of the country's rice production".
**Fix applied:** the reference was added to the bibliography and is now cited at the claim in §2.1.

### R1-M2 (Statistician/Editor) — Abstract mixes two estimands in one gradient sentence
"…strengthening monotonically from −0.13 (low-rice blocks) to −0.66 (rice-dominant) and reversing sign (+0.68) at low-rice Menoufia" reads as a single continuum, but −0.13/−0.66 are pooled D1 *stratum* estimates (the pooled low-rice stratum is itself negative) while +0.68 is S4's *site-level* E1. As written it implies a reversal inside one estimand.
**Fix applied:** the sentence is split — the stratum gradient is stated first, then the site-level reversal at Menoufia as a separate clause. The abstract was also tightened (see R1-m6) to 252 words.

### R1-M3 (Statistician) — Heterogeneity statistics promised in Methods are absent from Results
§3.2 states the pooled estimand reports "τ², I² and Cochran's Q"; Results report only τ². The frozen values (I² = 99.6–100.0%, Q = 902–8,483; `pooled_e1_meta.csv`) are unreported, and I² needs its interpretation stated: with thousands of blocks per site, within-site standard errors are tiny, so I² saturates and τ² is the interpretable heterogeneity scale.
**Fix applied:** one sentence added to §4.2 reporting the I²/Q ranges with that explanation; the full per-estimand values are tabled in Supplementary Table S6.

### R1-M4 (Agronomist) — S3 grouped with "the three northern rice-belt sites"
§4.2's channel-ordering sentence grouped S0, S1 and S3 as "northern rice-belt sites". S3 is the western-fringe, lowest-rice-share site whose HH-led pattern is precisely the exception the paper itself discusses (§5.1); the label contradicts the paper's gradient framing.
**Fix applied:** the sentence now lists the sites without the rice-belt label: "HH exceeds HV at S0, S1 and S3 (0.80 vs 0.59; 0.70 vs 0.57; 0.83 vs 0.65)".

### R1-M5 (Agronomist) — S4 called "low-rice control" in four places
§3.3 (decision-table Row 2 text), the Fig. 3 caption, the Fig. 4 caption and §5.2 all used "low-rice control". The audit's terminology discipline (finding m1) requires "low-rice contrast": S4 is a contrast site in an observational design, not an experimental control.
**Fix applied:** all four instances now read "low-rice contrast site" (figure captions also updated in `manuscript/figures/captions.md`). The §5.4 phrase "winter replication … is the natural control" was retained deliberately: it describes a future *season* as a design control, not S4.

### R1-M6 (Agronomist) — §2.1 asserts S4 is "maize- and cotton-dominated"
The draft's own §2.5 states the rice layer cannot identify maize or cotton. Asserting specific non-rice crops for S4 in §2.1 — with no cited crop layer — invites exactly the audit's M3 attack.
**Fix applied:** §2.1 now reads "dominated by non-rice summer crops, with no paddy flooding stage". (Delta-wide maize/cotton context in the Introduction is generic and retained.)

### R1-M7 (SAR physicist) — §2.2's "remaining tracks" parenthetical is wrong for S2
"…the remaining tracks (028_A, 007_D) are retained for sensitivity analyses only" — at S2 the primary track *is* 007_D; its remaining track is 028_A only.
**Fix applied:** "the remaining processed tracks (028_A at all five sites; 007_D at the four sites where it is not the primary track)".

### R1-M8 (Statistician) — No statement of the paper's significance-testing stance
The draft reports no p-values anywhere, under a frozen hierarchy (§3.2). Without one sentence of framing, a statistical reviewer will ask where the multiplicity correction is.
**Fix applied:** §3.2 now states: "No null-hypothesis significance tests are reported in this article: confirmatory statements rest on the pre-specified effect-size criteria of the decision table (Section 3.3) and on interval estimates."

### R1-M9 (SAR physicist) — §4.1 mislabels the Fig. 2 population
§4.1 called the trajectories "Regional (window-median)", while the Fig. 2 caption says "medians over the site crop panel". Verified against `src/05b_panel_audit.py`: `regional_db` is computed on the eligible crop panel (`prim`), so the caption is right and §4.1 was wrong.
**Fix applied:** §4.1 now reads "Regional (crop-panel-median) trajectories".

### R1-M10 (Statistician) — The promised secondary ML cross-validation scheme is reported nowhere
§3.5 specifies spatially blocked folds as the secondary scheme; no result from it appears in the draft. Its frozen results (`ml_benchmark.json`) are in fact *more* favourable to NISAR than LOSO (anomaly C−A ΔR² up to +0.154 for HGB, vs +0.060 LOSO) — the expected direction, since spatial folds test interpolation within known sites rather than transfer to an unseen site — which makes reporting it a credibility asset, not a liability.
**Fix applied:** the spatial-scheme results are tabled in Supplementary Table S14, and §4.6 gained a pointer sentence stating the direction honestly.

## Minor

### R1-m1 — E1 median bootstrap intervals computed but not tabled
§3.2 names the median with its 2 km super-block bootstrap CI as a site summary, but Table 2 prints the median without the interval. The intervals exist in `panel_audit_S0–S4.json`.
**Fix applied:** Supplementary Table S2 tables median + bootstrap CI per site and variable; the Table 2 caption now points to it.

### R1-m2 — D2 implementation details unstated
The D2 model is a statsmodels MixedLM (`ndvi ~ hv_db + hh_db`, block random intercepts); covariates with no within-season variation at a site are dropped from that site's adjusted fit; bootstrap replicate counts (60 per site, 24 pooled) appear nowhere.
**Fix applied:** software and the covariate-drop rule added to §3.3; replicate counts tabled in Supplementary Table S8.

### R1-m3 — SMAP support described only as "a handful of pixel centres"
Audit M5 asked for the actual counts and node handling. From `data/derived/confounders_smap.csv`: 6, 9, 6, 4 and 6 pixel centres per window at S0–S4; `sm_daily` is the AM overpass where available, PM otherwise.
**Fix applied:** §2.5 now states the counts and the AM-primary/PM-fallback rule.

### R1-m4 — Fig. 3 caption's RVI formula omits the linear-units qualification
"(c) RVI = 4·HV/(HH+HV)" — the ratio is of linear γ⁰, as §3.2 states.
**Fix applied:** caption now reads "RVI = 4·HV/(HH+HV) from linear γ⁰" (also in `captions.md`).

### R1-m5 — §5.2 calls the pooled RVI "near zero" without its value
The pooled RVI is −0.34 [−0.82, 0.42]: small and imprecise, not simply "near zero".
**Fix applied:** the sentence now carries the estimate and interval.

### R1-m6 — Abstract says SMAP "attenuated the HH association"
D2 attenuates the HH *coefficient* in the NDVI model, not an "association".
**Fix applied:** abstract now reads "attenuated the HH coefficient by 54–67%" (within the R1-M2 edit).

### R1-m7 — Per-site HV attenuation is sign-unstable and invisible in the main text
Pooled HV attenuation is −0.735 (coefficient increases), and §4.4's HV-robustness sentence is explicitly pooled-scoped and accurate. But per site the HV attenuation ratio is 1.36 (S0), 1.01 (S1) and −35.2 (S3) — sign flips of a near-zero unadjusted coefficient — and a reviewer reading `d_tests_S*.json` could ask why this is nowhere visible.
**Disposition:** not fixed in the main text (the pooled sentence is correct as scoped, and Row 2 as frozen does not condition on HV robustness); mitigated by full transparency in Supplementary Table S8, which tables both coefficients' attenuation per site with instability notes.

### R1-m8 — Reference [3] cited by publisher URL instead of DOI
All other journal references use DOI form. Verified live in this round: DOI 10.3390/rs18213777 resolves to the Shi et al. article.
**Fix applied:** the reference now uses https://doi.org/10.3390/rs18213777.

### R1-m9 — "Flagship" hype word in the Introduction
"the flagship early-product evaluation available at the time of writing" — editorialising a Q1 reviewer does not need.
**Fix applied:** "the most prominent early-product evaluation available at the time of writing".

### R1-m10 — Per-variable block-count deficits unexplained
Table 2's per-variable block counts fall slightly below the panel counts (e.g. S0 RVI 1,457 of 1,468) with no explanation in §3.1.
**Fix applied:** §3.1 gained the parenthetical "(per-variable analysed block counts can fall slightly below the panel count where a block's series is constant or incomplete; Table 2)".

### R1-m11 — No limitation sentence for the single block size
The frozen results contain no 250 m / 1 km / 2 km block-size sensitivity (audit M13), and the draft neither claims nor disclaims scale robustness.
**Fix applied (text):** §5.4 now states "All estimands are stated at the 500 m block scale; associations at finer or coarser aggregation were not part of the frozen analysis." The computation itself is deferred (below).

## Checked and found accurate (no fix needed)
- §3.1 eligibility wording vs `src/05b_panel_audit.py` (≥80% of in-mask pixels valid on ≥80% of matched dates; block-date valid-fraction ≥ 0.5; ≥4 dates) — exact match.
- §4.4's pooled decision-check enumeration vs `d_tests_pooled.json` `decision_table.checks` — all six truth values correct.
- "HGB ahead in three of five held-out sites" (§4.6) vs per-fold C−A ΔR² in `ml_benchmark.json` — positive at S0, S3, S4 only. Correct.
- Abstract claims vs Results: every abstract number appears in Results with its interval (numbers audit).
- Prohibited-claims discipline re-run on the rebuilt text: no validation/ground-truth language for 2026, S4 never "no-rice", no causal mediation phrasing, pooled decision table reported as matching no row (builder's verify step + manual grep).

## Deferred to round 2 / pre-submission (with reasons)
1. **Block-size sensitivity computation (250 m / 1 km / 2 km).** Not present in the frozen results files; computing it is new analysis outside this round's mandate (text/caption fixes and already-computed results only). The v1 pilot's regional scale sensitivity must not be transplanted — different estimand and population. §5.4 now disclaims it (R1-m11).
2. **Leave-one-site-out influence for the pooled estimates and leave-one-date-out for regional series.** Not retained in the frozen results files; same reason as (1).
3. **Matching gap table (signed optical–radar gaps, unmatched dates by site/sensor).** Partially covered by Table 1 and Supplementary Table S1 (analysis-set flows); the full gap distribution is not a frozen results file.
4. **Fresh NISAR-agriculture literature search and DOI re-verification at submission** (audit m4) — a submission-stage task by definition; two records were nevertheless corrected in this round (see `docs/LITERATURE.md` fixes for Attema & Ulaby 1978 and Veloso et al. 2017).
5. **External pre-registration of the analysis plan** — cannot be created retrospectively; the draft already uses the defensible "pre-specified in a versioned analysis plan" wording.

## Supplement built in this round
`manuscript/supplementary.md` / `supplementary.docx`, generated by `manuscript/build_supplement.py` strictly from `results/tables/*` (plus the S0 Landsat-mask panel preserved in git history at commit `21801c9`, labelled as such): S1 analysis-set flows; S2 E1 medians with bootstrap CIs; S3 E3 spatial summaries; S4 E4 first differences; S5 double-anomaly full table; S6 pooled meta-analysis incl. I²/Q and block-level sensitivity; S7 D1 by site and stratum; S8 D2 full (both coefficients, bootstrap counts, instability notes); S9 D3 full; S10 D5 controls full; S11 D6 term shares and fitted parameters; S12 decision-table check matrix; S13 full-window sensitivity; S14 ML spatially blocked scheme and LOSO per-fold deltas; S15 S0 aggregation-order comparison (base panel); S16 S0 Landsat-mask provenance panel. One transparency note is included: track-specific (028_A / 007_D) confirmatory summaries were not retained as results files, so no per-track table is presented rather than reconstructed.
