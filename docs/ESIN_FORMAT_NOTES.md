# ESIN Format Notes — Earth Science Informatics Submission Version

*Prepared 2026-12-01 for the ESIN build in `manuscript-esin/`. All guideline
facts below were verified live on 2026-12-01 against the journal's own
submission-guidelines page. **Nothing has been submitted anywhere**; this
version is a prepared package awaiting Mohamed's review and go-ahead.*

## Sources (accessed 2026-12-01)

- ESIN submission guidelines:
  https://link.springer.com/journal/12145/submission-guidelines
- ESIN journal page / editorial board (Editor-in-Chief: Hassan A. Babaie,
  Department of Geosciences, Georgia State University):
  https://link.springer.com/journal/12145 and
  https://link.springer.com/journal/12145/editorial-board
- ESIN free-route and quartile facts: `docs/JOURNAL_SHORTLIST_FREE.md`
  (Springer journal page: subscription route "no APC charges apply";
  JIF 4.2 (2025), JCR Q1 Geosciences, Multidisciplinary).
- GCOV dataset citation year/creator: DataCite record for
  https://doi.org/10.5067/NIL2GCOV-P1 (creator NASA/JPL/NISAR; publisher
  NASA Alaska Satellite Facility DAAC; publication year 2026), via
  https://api.datacite.org/dois/10.5067/NIL2GCOV-P1

## Guideline facts applied

- **Article types** (guidelines, "Types of Papers"): research article,
  methodology article (experimental, computational, simulation,
  theoretical), software article, review article; the type is identified
  during submission. Research-article structure given by the journal
  (Title/Abstract, Introduction, Methods, Results, Discussion,
  Conclusions, Acknowledgements, References, Figures, Tables) matches the
  manuscript's existing structure, which is retained unchanged, including
  all section numbering (so every internal cross-reference survives).
- **Abstract**: 150–250 words, unstructured, no undefined abbreviations
  and no references. The ESIN abstract is a new, framework-led abstract
  within this limit (see build script; word count verified at build).
- **Keywords**: 4–6. The ESIN version uses 6 (the Elsevier master uses 7).
- **Citations**: **author–date** in text — name and year in parentheses,
  e.g. (Thompson 1990); two authors joined by "and"; three or more as
  "et al.". Narrative citations as Author et al. (Year).
- **Reference list**: alphabetised by the first author's surname (then
  chronologically); format "Surname Initials (Year) Title. Journal
  abbreviation Volume:pages. https://doi.org/…", DOIs always as full
  links; journal names in standard (LTWA) abbreviation; "et al." accepted
  for long author lists. All 30 references of the master are carried over
  and reformatted; none added, none dropped (the earlier deletion of the
  unsupported rice-share reference stands).
- **Text format**: Word (.docx); plain font (guideline example: 10-point
  Times Roman); equation editor for equations (the build keeps real OMML
  equation objects, as in the master); tables via the table function;
  figures in the body of the text; figure captions begin "**Fig. N**" with
  no punctuation after the number; table captions above the tables.
- **Declarations**: a "Statements and Declarations" / "Declarations"
  section before the reference list is mandatory; submissions without the
  relevant declarations are returned as incomplete. Required here:
  Funding, Competing interests, Author contributions, Data availability,
  Code availability. Author-contribution and competing-interest
  information must **also** be entered in the submission interface — only
  the interface version is used in the published article.
- **Data availability**: mandatory for original research; the statement
  (public repository + public data sources) is carried over from the
  master, with code availability split into its own statement naming the
  GitHub repository, per the brief's prominence requirement.
- **Length**: the guidelines state no page/word limit for research or
  methodology articles and the journal levies no page charges on the
  subscription route — the full-length manuscript (≈13,000 words,
  6 figures, 5 tables, 37-table supplement as Online Resources) is
  submittable without condensation.
- **Supplementary material**: Springer publishes SI as received, referred
  to in text as "Online Resource"; the existing supplementary document
  (built for the Elsevier master) is retained as the SI source and can be
  supplied as PDF at submission.

## Decisions taken

- **Article type: Methodology article.** Rationale: the reframed
  contribution is a computational evaluation approach — a pre-specified,
  fully scripted protocol (frozen plan, common-support panel design,
  mechanism-discrimination battery with binding decision table, paired
  benchmark, leave-one-site-out added-value benchmark) that other
  scientists can reproduce and apply to other missions, sensors and
  agricultural systems, which is exactly the journal's definition of a
  methodology article ("a new or revised … computational … approach,
  method, test, analysis … procedure", with Methods detailed enough to
  reproduce and apply the method). The Nile Delta NISAR results are the
  method's demonstration/testing case. Fallback: the manuscript's section
  structure is also the journal's research-article structure, so if the
  editorial office prefers the research-article type, re-typing at
  submission requires no structural change.
- **Title: kept verbatim** — "When Radar Greenness Diverges from Optical
  Greenness: Early NISAR L-Band Observations over Irrigated Croplands in
  the Nile Delta" (Mohamed's title; no ESIN requirement conflicts with
  it, so no approval-flagged change arises).
- **Authorship**: Mohamed Tamer Mohamed (first + corresponding),
  Omar Mohamed Aloush, Eslam Mohamed Farahat — order and details as
  instructed by Mohamed on 2026-12-01. Mohamed and Eslam share
  affiliation 1 (Communications and Information Engineering Program,
  Zewail City of Science and Technology); Omar is affiliation 2 (School
  of Computational Sciences & Artificial Intelligence, Zewail City of
  Science and Technology). All three e-mails are given on the title page.
  The author block is fully specified — no placeholders remain.
- **Author contributions**: equal division per Mohamed's instruction,
  implemented in Springer's CRediT listing format (see
  `manuscript-esin/build_manuscript_esin.py`, `CONTRIBUTIONS`): the three
  authors share seven roles identically (Conceptualization, Methodology,
  Investigation, Validation, Formal analysis, Resources, Writing –
  review and editing); Mohamed Tamer Mohamed additionally carries
  Writing – original draft and Project administration (first/corresponding
  author); Omar Mohamed Aloush additionally carries Data curation and
  Software; Eslam Mohamed Farahat additionally carries Data curation and
  Visualization — nine role credits each. No Funding acquisition (no
  funding) and no Supervision role.
