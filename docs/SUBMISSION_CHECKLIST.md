# Submission-Readiness Checklist — Undula NISAR Paper

*Workstream H4, 2026-12-01; updated 2026-12-01 (ESIN version; ESIN
package completed 2026-12-01). Status of
the manuscript package for "When Radar Greenness Diverges from Optical
Greenness: Early NISAR L-Band Observations over Irrigated Croplands in
the Nile Delta". **Nothing has been submitted anywhere.** Mohamed has
chosen the venue: **Earth Science Informatics** (Springer; §B3), and an
ESIN-formatted, methodology-reframed version is prepared in
`manuscript-esin/` (§A). The Elsevier-style master in `manuscript/`
remains intact as the alternate-format version. **The ESIN submission
package is complete** — manuscript, ESIN supplementary material and
cover letter (Word + PDF) are all in `manuscript-esin/`; the only
remaining items are the human ones in §B5–§B7 and the final
pre-submission pass in §C.*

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
  37 tables (S1–S36 + S14b), built strictly from frozen results files.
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
- [x] **ESIN submission version** — `manuscript-esin/manuscript_esin.docx`
  (+ Markdown mirror + reading PDF), built by
  `manuscript-esin/build_manuscript_esin.py` without touching the
  Elsevier master: framework-led abstract (247 words) and introduction,
  framework description at the head of §3.1, author–date citations and
  an alphabetised Springer-style reference list (30 references), full
  three-author block, and Springer declarations (Funding, Competing
  interests, Author contributions, Data availability, Code
  availability). Guideline basis: `docs/ESIN_FORMAT_NOTES.md` (verified
  live 2026-12-01). Article type chosen: **methodology article**.
  Verified at build: 28 OMML equations (11 display), 6 figures,
  5 tables, no placeholders. Numbers spot-audit for the reframed text:
  `docs/NUMBERS_AUDIT.md` ESIN addendum, 8/8 PASS. Layout normalised
  per Mohamed's instruction (Times New Roman throughout, 2.54 cm
  margins, all text black).
- [x] **ESIN cover letter draft** — `manuscript-esin/cover_letter_esin.md`,
  addressed to the ESIN Editor-in-Chief (Prof. Hassan A. Babaie),
  marked "DRAFT — not sent", with bracketed team confirmations.
- [x] **ESIN supplementary material** — `manuscript-esin/supplementary_esin.docx`
  (+ Markdown mirror + PDF), built by
  `manuscript-esin/build_supplement_esin.py`: the same 37 tables and
  numbering as the master supplement (the build verifies its CSVs are
  byte-identical to the master's and that the Markdown table portion
  matches), re-fronted with the ESIN title page (full three-author
  block, affiliations, e-mails) and the ESIN layout normalisation
  (Times New Roman, 2.54 cm margins, all text black — verified
  programmatically at build: 37 `w:tbl`, fonts Times New Roman only,
  colours 000000 only, margins 1440 twips, no placeholders).
- [x] **ESIN cover letter (Word)** — `manuscript-esin/cover_letter_esin.docx`
  (+ PDF), rendered from the Markdown draft by
  `manuscript-esin/build_cover_letter_esin.py` with the same layout
  normalisation; the "DRAFT — not sent" marking and both bracketed
  team-confirmation statements are carried over verbatim (asserted at
  build).

## B. Only Mohamed / the team can decide or supply

- [x] **B1. Co-author list, order and affiliations — DONE (2026-12-01).**
  Mohamed supplied the full author block: (1) Mohamed Tamer Mohamed
  (first + corresponding; Communications and Information Engineering
  Program, Zewail City of Science and Technology;
  s-mohamed.tamer@zewailcity.edu.eg); (2) Omar Mohamed Aloush (School of
  Computational Sciences & Artificial Intelligence, Zewail City of
  Science and Technology; s-omar.aloush@zewailcity.edu.eg);
  (3) Eslam Mohamed Farahat (Communications and Information Engineering
  Program, Zewail City of Science and Technology;
  s-eslam.farahat@zewailcity.edu.eg). The ESIN version carries the full
  block with no placeholders; the Elsevier master still carries the
  "[Co-authors to be added]" placeholder (only the ESIN build was
  authorised to replace it).
- [x] **B2. CRediT author contributions — DRAFTED (2026-12-01).**
  Mohamed instructed an equal division among the three authors with his
  first authorship as the distinction (superseding the earlier
  deferral). The ESIN version's Author contributions statement (Springer
  CRediT listing format) gives each author nine role credits: seven
  roles shared identically (Conceptualization, Methodology,
  Investigation, Validation, Formal analysis, Resources, Writing –
  review and editing), with Mohamed Tamer Mohamed additionally carrying
  Writing – original draft and Project administration, Omar Mohamed
  Aloush additionally Data curation and Software, and Eslam Mohamed
  Farahat additionally Data curation and Visualization. No Funding
  acquisition (no funding) and no Supervision role. Note: Springer also
  requires the contributions to be entered in the submission interface;
  only the interface version is published.
- [x] **B3. Final journal choice — DECIDED (2026-12-01).**
  **Earth Science Informatics** (Springer, JCR Q1, IF 4.2), under
  Mohamed's hard zero-cost criterion; ladder and verification in
  `docs/JOURNAL_SHORTLIST_FREE.md` (fallbacks: Journal of Remote
  Sensing (AAAS, diamond OA), then Advances in Space Research). JAG is
  excluded under the criterion (gold OA, APC USD 3,670, no free route).
- [x] **B4. Publication-fee route — SETTLED by B3.** ESIN's subscription
  route carries no APC and no page charges (verified live 2026-12-01,
  `docs/JOURNAL_SHORTLIST_FREE.md`). **Bonus decision at submission
  (optional):** the STDF/EKB–Springer transformative agreement could
  make the paper open access at no cost — Zewail City is on the
  participating-institutions list and ESIN is JCR Q1 — but a reported
  post-1-April-2026 Q1-only funding restriction is secondary-source
  only and approval is post-acceptance; confirm with STDF
  (OAsupport@stdf.eg) only if the team wants the OA upgrade. The free
  subscription route does not depend on it.
- [ ] **B5. Cover-letter confirmations.** The bracketed statements in
  `manuscript-esin/cover_letter_esin.md` / `.docx` (all authors approved; no
  competing interests / no funding) must be confirmed by the full
  author team; the letter's date completed. (The same bracketed items
  remain in the Elsevier master's `manuscript/cover_letter.md`.)
- [ ] **B6. One remaining verification item for the team.**
  Reference Ribbes & Le Toan 1999: Crossref/OpenAlex/Semantic Scholar
  all list F. Ribbes as sole author while the manuscript follows the
  field's usual "Ribbes & Le Toan" form — confirm against the publisher
  PDF (see `docs/REFERENCE_SWEEP.md`). (Mohamed's Zewail City
  affiliation, formerly item (i), is confirmed by his 2026-12-01
  author-block instructions.)
- [ ] **B7. Suggested reviewers / ORCID iDs** — if the ESIN portal
  requests suggested reviewers, these come from the team; ORCID iDs
  for all authors should be added at submission if available. (No
  funding is declared.)

## C. Journal-specific formatting — venue chosen (§B3): ESIN

- [x] **Earth Science Informatics formatting — DONE (2026-12-01).**
  The ESIN version in `manuscript-esin/` applies the journal's current
  submission guidelines (verified live; `docs/ESIN_FORMAT_NOTES.md`):
  methodology-article framing, 247-word unstructured abstract,
  6 keywords, author–date citations, alphabetised Springer-style
  references with full DOI links, declarations section, full author
  block. At submission: upload `manuscript_esin.docx`,
  `manuscript-esin/supplementary_esin.pdf` as the Online Resource,
  the cover letter file (`manuscript-esin/cover_letter_esin.docx`),
  figure files as supplied by the portal, and enter the Author
  contributions and Competing interests in the submission interface
  as well.
- [ ] Final pre-submission pass (at submission time, on Mohamed's
  go-ahead): proof-read of the ESIN draft, ORCID iDs, completion of the
  cover-letter date, removal of the cover letter's bracketed
  confirmations once the team confirms them (§B5), and a last check
  that no placeholder text remains in the submitted files.
- *Superseded branches (kept for the record):* JAG / IEEE TGRS /
  Int. J. of Remote Sensing formatting notes from the pre-decision
  version of this checklist no longer apply; the Elsevier master in
  `manuscript/` remains available should the team revisit the venue.
