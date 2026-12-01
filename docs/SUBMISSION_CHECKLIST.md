# Submission-Readiness Checklist — Undula NISAR Paper

*Workstream H4, 2026-12-01. Status of the manuscript package for "Seasonal
Agreement Between NISAR L-Band Backscatter and Optical Greenness in the Nile
Delta: A Five-Site Panel Study". **Nothing has been submitted anywhere.**
The plan's primary target is the International Journal of Applied Earth
Observation and Geoinformation (JAG); the final venue is Mohamed/the team's
decision (see §B3).*

## A. Done

- [x] **Manuscript draft** — `manuscript/manuscript.docx` (+ Markdown mirror),
  Elsevier/GeoTokNet style, ~10,400 words incl. tables, abstract 252 words,
  28 real OMML equations, numbered sections, bracket citations.
- [x] **Figures** — 6 publication figures (300 dpi PNG + PDF,
  `manuscript/figures/`), values programmatically spot-checked against the
  frozen results files.
- [x] **Tables** — 5 main tables embedded as real Word tables; CSV/Markdown
  versions in `manuscript/tables/`.
- [x] **Supplementary material** — `manuscript/supplementary.docx/.md`,
  20 tables (S1–S19 + S14b), built strictly from frozen results files.
- [x] **Analysis integrity** — analysis plan frozen as v2.0 *before* S1–S4
  outcomes were computed; full test suite green (55/55); pipeline and results
  files versioned.
- [x] **Reviewer-hardening** — two adversarial rounds
  (`docs/DRAFT_REVIEW_ROUND1.md`, `docs/DRAFT_REVIEW_ROUND2.md`):
  3 Critical + 10 Major + 10 Minor round-1 findings addressed; round-2
  sensitivity computations (leave-one-site-out pooled influence, matching-gap
  table, 1–2 km block-size sensitivity) added and labelled post-freeze
  sensitivity.
- [x] **Numbers audit** — `docs/NUMBERS_AUDIT.md`: 396 quantitative claims
  checked against frozen results, 100% match after adjudication; round-2
  addendum 14/14.
- [x] **Reference sweep** — `docs/REFERENCE_SWEEP.md` (Workstream H4):
  18 of 26 references verified as printed, 7 metadata errors corrected
  (incl. one wrong author list/year/volume), 1 flagged discrepancy (see §B6).
- [x] **Highlights** — `manuscript/highlights.md`: 5 highlights, each
  ≤ 85 characters, drawn strictly from reported findings. (Kept as a separate
  file: the GeoTokNet style reference has no Highlights section.)
- [x] **Cover letter draft** — `manuscript/cover_letter.md`, addressed to the
  JAG Editor, marked "DRAFT — not sent", with bracketed confirmations.
- [x] **Public repository** — code, frozen plan, derived tables, results and
  generation scripts at https://github.com/MohamedO6/undula-nisar-nile-delta,
  cited in the Data Availability statement.

## B. Only Mohamed / the team can decide or supply

- [ ] **B1. Co-author list, order and affiliations.** The manuscript carries
  first author Mohamed Tamer Mohamed and the placeholder
  "[Co-authors to be added]". Names, order and each author's affiliation must
  be supplied by the team.
- [ ] **B2. CRediT author contributions.** Explicitly deferred by Mohamed to
  a joint session; no contributions section exists yet. Elsevier requires one
  at submission.
- [ ] **B3. Final journal choice.** Plan's primary target: **JAG** (Elsevier,
  Q1, IF 8.2). Alternatives documented in `docs/LITERATURE.md` §6 and
  `docs/PUBLICATION_ROUTES.md`. This choice interacts with B4 and must be
  made before §C formatting is applied.
- [ ] **B4. Publication-fee route.** Mohamed's constraint: publish for free
  if possible, without reshaping the paper. Facts from
  `docs/PUBLICATION_ROUTES.md` (verified 2026-11-30, re-verify at
  submission): JAG is gold OA, APC USD 3,670 — Egypt (Research4Life Group B)
  qualifies for at most a 50% Elsevier discount, and **no** EKB–Elsevier
  publishing agreement exists, so JAG cannot be made free. Genuine zero-cost
  routes: Earth Science Informatics (Springer hybrid, subscription route
  free; possibly free OA under the STDF/EKB deal if the team's Egyptian
  affiliations qualify — Q1-funding condition to confirm with STDF),
  IEEE TGRS (free only via traditional submission at ≤ 10 printed pages),
  Advances in Space Research and Int. J. of Remote Sensing (fully free
  subscription routes). The team must pick the venue/route knowing this
  trade-off.
- [ ] **B5. Cover-letter confirmations.** The bracketed statements in
  `manuscript/cover_letter.md` (all authors approved; no competing
  interests) must be confirmed by the full author team; the letter's date
  and signatory block completed.
- [ ] **B6. Two verification items for the team.**
  (i) Mohamed Tamer's affiliation is currently the Zewail City affiliation
  from his GeoTokNet paper (Communications and Information Engineering
  Program, Zewail City of Science and Technology; e-mail
  s-mohamed.tamer@zewailcity.edu.eg) — confirm it is the affiliation to use
  for this paper (it also matters for the STDF/EKB eligibility in B4).
  (ii) Reference [10] (Ribbes & Le Toan 1999): Crossref/OpenAlex/Semantic
  Scholar all list F. Ribbes as sole author while the manuscript follows the
  field's usual "Ribbes & Le Toan" form — confirm against the publisher PDF
  (see `docs/REFERENCE_SWEEP.md`).
- [ ] **B7. Suggested reviewers / funding statement** — if the chosen
  journal's portal requests suggested reviewers or a funding declaration,
  these come from the team. (No funding is declared in the current draft.)

## C. Journal-specific formatting — apply once the venue is chosen (§B3)

- [ ] Re-check the target journal's current Guide for Authors and apply its
  specifics: reference-list details (author truncation threshold, DOI
  format), figure file requirements (format/resolution at upload),
  graphical abstract if required, Highlights upload (already drafted, §A).
- [ ] If **JAG**: submit via Editorial Manager with the Elsevier article
  template conventions already approximated by the current build; confirm
  word/figure limits and the CRediT + declaration-of-interest forms.
- [ ] If **IEEE TGRS**: reformat to IEEE two-column and compress to the
  ≤ 10 printed-page budget (move extended tables to the supplement) to stay
  on the free traditional route.
- [ ] If **Int. J. of Remote Sensing**: confirm all figures survive
  greyscale print (colour is online-only/free; print is B&W).
- [ ] If **Earth Science Informatics**: consider the informatics/methods
  framing variant of title/abstract noted in `docs/PUBLICATION_ROUTES.md`.
- [ ] Final pre-submission pass: proof-read of the typeset-style draft,
  ORCID iDs for all authors, and a last check that no placeholder text
  ("[Co-authors to be added]", bracketed cover-letter items) remains.
