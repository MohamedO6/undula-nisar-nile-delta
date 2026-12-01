# Draft Review — Round 2 (Workstream H3)

Date: 2026-12-01. Scope: the three computations deferred by round 1
(`docs/DRAFT_REVIEW_ROUND1.md`, deferred items 1–3) because they did
not exist in the frozen results. All three are **sensitivity**
analyses under the frozen plan's design (block sizes are
pre-specified in `docs/SITES_AND_DESIGN.md`) or exact recomputations
from frozen summaries. None alters a headline estimand, the frozen
plan, or any existing results file; all outputs are new files
produced by `src/08_sensitivity_round2.py` (commit `56c5f39`), and
every appearance in the manuscript or supplement is labelled
"sensitivity (post-freeze)".

## 1. Leave-one-site-out pooled influence — computed

**Method.** Step 05c's `dl_meta` (DerSimonian–Laird on the Fisher-z
scale), unchanged, applied to the per-site estimates stored in
`pooled_panel.json` (`per_site_z`), dropping one site at a time
(k = 4), for E1 and double-anomaly E1 × {HV, HH, RVI} (30 rows).
Outputs: `results/tables/loso_pooled_influence.csv` / `.json`;
Supplementary Table S17; one sentence added to §4.2.

**Machinery check.** With no site dropped, the recomputation
reproduces every frozen pooled estimate in `pooled_panel.json`
**exactly** (maximum absolute difference 0.0 across all six pools,
including CIs and τ²). This is asserted by
`tests/test_sensitivity_round2.py::test_loso_full_pool_reproduces_pooled_panel_exactly`.

**Results (pooled ρ range over the five exclusions; full pool in
brackets).**

| Estimand | Variable | LOSO range | Extremes |
|---|---|---|---|
| E1 | HH | 0.677 – 0.759 [0.713] | min drop S3; max drop S2 |
| E1 | HV | 0.586 – 0.655 [0.631] | min drop S4; max drop S2 |
| E1 | RVI | −0.567 – −0.209 [−0.336] | min drop S4; max drop S0 |
| DA E1 | HH | 0.488 – 0.563 [0.534] | min drop S0; max drop S2 |
| DA E1 | HV | 0.412 – 0.517 [0.466] | min drop S4; max drop S1 |
| DA E1 | RVI | −0.265 – −0.044 [−0.133] | min drop S4; max drop S0 |

No exclusion changes any pooled sign or conclusion; the RVI pool is
the most influence-sensitive (excluding low-rice S4 sharpens it to
−0.567 [−0.757, −0.290], the only LOSO RVI interval excluding zero),
which is the expected behaviour given S4 is the sign-reversed site —
and is visible to the reader in Table S17 rather than hidden.

## 2. Matching-gap table — computed; manuscript wording verified

**Method.** Step 05's `match_dates` replicated exactly over each
site's full NISAR date set (the `build_panel` procedure), restricted
to the frozen primary track; per-date detail in
`results/tables/matching_gaps.csv`, per-site aggregates in
`matching_gaps_summary.json`; Supplementary Table S18.

**Results.** All 49 primary-track dates matched (S0 10/10, S1 10/10,
S2 9/9, S3 10/10, S4 10/10), and in fact all 113 NISAR dates of all
tracks matched, so there are no unmatched dates to explain. Realised
|gap|: 0 d ×16, 1 d ×29, 2 d ×4 (median 1, maximum 2 — the ±4-day
window was never binding beyond 2 days). Matched counts reproduce
each site's audited `dates_primary` exactly.

**Wording check.** §2.3's description ("nearest unused optical date
within ±4 days, by date and quality only… no lag search") is exactly
the implemented rule and is **not contradicted** by the table; no
corrective fix was needed. One supported clause was added to §2.3
stating the realised match rate and gaps, with the Table S18 pointer.
Optical dates are those retained after step-02 processing; dates
removed upstream never enter matching (stated in the S18 caption).

## 3. Block-size sensitivity (1 km / 2 km) — computed as labelled approximation; 250 m — not computed, reason stated

**Method.** From each site's frozen 500 m primary crop panel: coarse
block-date values are **medians of constituent 500 m block medians**
(the mandated label, carried in every output row, the §5.4 text and
the Table S19 caption). A coarse block enters when ≥ half of its
constituent 500 m blocks are crop-panel blocks (≥2 of 4 at 1 km;
≥8 of 16 at 2 km); a coarse block-date requires ≥ half of the coarse
block's panel constituents to contribute. E1 then uses the identical
per-block Spearman (≥4 dates) and Fisher-z random-effects summary as
steps 05/05b. Outputs: `results/tables/blocksize_sensitivity.csv` /
`.json`; Supplementary Table S19; the §5.4 "Block scale" bullet was
rewritten (it previously disclaimed any coarser-scale analysis).

**Results (random-effects ρ, 500 m → 1 km → 2 km).** No sign change
anywhere (30/30 coarse rows). HH: rises at S0 (0.80→0.82→0.85), S1
(0.70→0.73→0.75), S3 (0.83→0.85→0.86), S4 (0.68→0.69→0.70); falls at
S2 (0.46→0.42→0.42). HV: rises at S0, S1, S4 (S4 flat at 1 km,
−0.001), flat at S3, slightly lower at S2 (0.52→0.49→0.52). RVI
magnitude grows monotonically at **every** site (e.g. S0
−0.72→−0.81→−0.87; S4 +0.68→+0.69→+0.72). Direction: aggregation
smooths block-level noise rather than diluting the within-block
signal, so this estimand does **not** reproduce the v1 pilot's
regional-correlation drop at coarser blocks (0.667 → 0.571 at
1 km/4 km) — a different estimand (one correlation of regional
series vs the distribution of within-block correlations), a contrast
stated in the Table S19 caption. Coarse block counts: 86–384 blocks
at 1 km and 22–98 at 2 km per site (S1 smallest, as expected from its
318-block panel); all sites were estimable at both sizes, so no
site had to be reported as not estimable.

**250 m — not computed.** Exact 250 m block medians cannot be
recovered from the retained products: steps 02/04 streamed the
source rasters and stored only 500 m block medians
(`data/derived/per_block_*.csv`); no per-pixel backscatter or NDVI
rasters are retained. Rather than fabricate a finer scale from a
coarser median, the supplement and §5.4 state this limitation
explicitly.

## Verification

- Manuscript rebuilt (`build_manuscript.py`): **28 m:oMath elements**
  (11 display equations), **6 embedded figures**, 17 tables, abstract
  unchanged at 252 words, 26 references. The builder's verify flags
  are the same pre-existing verbatim published-title artefacts
  adjudicated in round 1 ('behavior', 'modeling', "Validation of the
  NISAR…" — reference titles; 'validation' hits are all
  "cross-validation"); no new prohibited phrase was introduced
  (S4 remains "low-rice"; all new text is labelled sensitivity).
- Supplement rebuilt (`build_supplement.py`): 20 tables (S1–S19 +
  S14b); the supplement intro and builder docstring now disclose
  that S17–S19 are post-freeze sensitivity computations.
- Numbers audit for the new claims only: appended to
  `docs/NUMBERS_AUDIT.md` — **14/14 MATCH, 0 mismatches**, including
  cell-level diffs of Tables S17–S19 against their source files.
- Repo tests: full suite green, including the new
  `tests/test_sensitivity_round2.py` (3 tests: exact LOSO
  reproduction, LOSO coverage, aggregation median/inclusion rules).

## Not computed in this round (with reasons)

- **Leave-one-date-out for regional (E2) series** (round-1 deferred
  item 2, second half): not in this round's tasking; the LOSO pooled
  influence — the half bearing on the headline pooled claims — is
  done. E2 is descriptive with 9–10 points per site, and its
  leave-one-out range is largely a restatement of the date count.
- **250 m block size**: not computable from retained products
  (above); stated as a limitation in §5.4 and Table S19 instead.
- No other deferred item was silently dropped: round-1 items 4
  (literature sweep at submission) and 5 (external pre-registration)
  remain submission-stage items by their nature.
