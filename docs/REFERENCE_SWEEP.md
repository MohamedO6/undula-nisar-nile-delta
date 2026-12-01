# Reference Sweep — Undula NISAR Manuscript

*Workstream H4, 2026-12-01. Every reference in `manuscript/manuscript.md` (26 items)
was checked against the Crossref record for its DOI; Zenodo DOIs were checked
against DataCite; the one DOI not registered with Crossref (ref. [12], a
J-STAGE/JaLC DOI) was checked against the JaLC CSL metadata and the J-STAGE
article page. Corrections were applied in `manuscript/build_manuscript.py`
(the source of truth) and the manuscript was rebuilt and re-verified
(28 OMML elements, 6 figures, 26 references cited).*

**Outcome summary: 18 verified as printed · 7 corrected · 1 verified with a
flagged author-list discrepancy ([10]) · 0 unverifiable.**

| # | Key | Status | Record checked | Notes |
|---|---|---|---|---|
| [1] | rosen2025 | **Corrected** | Crossref 10.1109/MGRS.2025.3578258 | Title as printed added "(NISAR)", which is not in the official title ("The NASA-ISRO SAR Mission: A summary"); volume/issue/pages were missing. Now: *IEEE Geosci. Remote Sens. Mag.* 13 (2) (2025) 8–34, title per record. Authors (Rosen, Bawden, Barela, …) correct. |
| [2] | chapman2024 | Verified | Crossref 10.1109/IGARSS53475.2024.10640858 | Title, IGARSS 2024, pp. 6623–6627 all match. |
| [3] | shi2026 | **Corrected** | Crossref 10.3390/rs18213777 | Author prefix was "C. Shi, C. Zhou, **Y. Yi**, et al." — Yi (Yaning) is the 6th author; the 3rd is C. Liu (Chuanqi). Now "C. Shi, C. Zhou, C. Liu, et al." Journal/vol/issue/article (Remote Sens. 18 (21) 3777) correct. |
| [4] | lal2025 | Verified | Crossref 10.34133/remotesensing.0729 | All four authors, journal, vol. 5, article 0729 match. |
| [5] | huang2021uavsar | **Corrected** | Crossref title query → 10.1016/j.rse.2020.112180 | Bibliographic details correct (RSE 253, 112180, authors correct) but the DOI was missing from the entry; added. |
| [6] | anconitano2024 | Verified | Crossref 10.3390/rs16111975 | Authors, Remote Sens. 16 (11) 1975 match. |
| [7] | kraatz2021 (was "whelen2020") | **Corrected — major** | Crossref 10.1029/2020EA001363 | The entry paired the correct title and DOI with the **wrong authors, year and volume**. The record is: S. Kraatz, S. Rose, M.H. Cosh, N. Torbick, X. Huang, P. Siqueira, *Earth Space Sci.* **8 (1) (2021)**. (Real Whelen & Siqueira papers exist but none carries this title; a Crossref author+title search confirmed the conflation.) Entry rewritten and the internal citation key renamed `whelen2020` → `kraatz2021`. No in-text author-name mention existed, so no body text was affected. |
| [8] | nihar2026 | Verified | Crossref 10.1109/JSTARS.2026.3672479 | Authors, JSTARS 19, pp. 9998–10012 match. |
| [9] | letoan1997 | Verified | Crossref 10.1109/36.551933 | All eight authors, IEEE TGRS 35 (1), 41–56 match. (Original title's US spelling "modeling" retained verbatim.) |
| [10] | ribes1999 | Verified — **⚠ author-list discrepancy, unchanged** | Crossref 10.1080/014311699213172; OpenAlex; Semantic Scholar | Title, journal, 20 (4), 745–765, year all verified. **However:** all three bibliographic records list **F. Ribbes as sole author**, while the manuscript prints "F. Ribbes, T. Le Toan" — the form under which the paper is widely cited in the field. The publisher's page could not be loaded during this sweep, and legacy Taylor & Francis Crossref deposits are known to be incomplete, so the entry was **left unchanged** rather than corrected on contested metadata. **Action for the team: confirm the author list against the publisher PDF before submission.** |
| [11] | inoue2002 | Verified | Crossref 10.1016/S0034-4257(01)00343-1 | All seven authors, RSE 81 (2–3), 194–204 match. |
| [12] | nakamura2017 | Verified (not in Crossref) | JaLC CSL metadata via doi.org content negotiation + J-STAGE article page for 10.11440/rssj.37.93 | DOI is registered with JaLC, not Crossref (Crossref returns 404 — expected, not a defect). JaLC record confirms: Nakamura Kazuki & Moriyama Toshifumi, *J. Remote Sens. Soc. Japan* 37, pp. 93–104, 2017; J-STAGE places it in issue 2 and hosts the English abstract, whose topic matches the manuscript's English rendering of the Japanese title. |
| [13] | huang2021inund | **Corrected** | Crossref 10.1029/2020EA001554 | Volume/issue were missing; record gives *Earth Space Sci.* **8 (3)** (2021). Added. Authors/title correct. |
| [14] | segami2026 | Verified | Crossref 10.3390/rs18020370 | Authors, Remote Sens. 18 (2) 370 match. |
| [15] | mandal2020 | Verified | Crossref 10.1016/j.rse.2020.111954 | All eight authors, RSE 247, 111954 match. |
| [16] | veloso2017 | Verified | Crossref 10.1016/j.rse.2017.07.015 | Authors, RSE 199, 415–426 match. (Original title's US spelling "behavior" retained verbatim.) |
| [17] | khabbazan2019 | Verified | Crossref 10.3390/rs11161887 | Authors, Remote Sens. 11 (16) 1887 match. |
| [18] | maze2025 | **Corrected** | Crossref 10.1016/j.isprsjprs.2025.08.019 | Author prefix order was wrong ("…R. Elsawy, M.O. Taqi, A.S. Moussa, et al."); the record order is Maze, Attaher, **Taqi**, Elsawy, Gad El-Moula, Hashem, Moussa. Now "M. Maze, S. Attaher, M.O. Taqi, et al." Journal/vol./pages (ISPRS J. 229, 239–253) correct. |
| [19] | ali2021 (was "ali2020") | **Corrected** | Crossref 10.1016/j.ejrs.2020.06.007 | Entry gave year (2020) with no volume/pages. The record places the article in *Egypt. J. Remote Sens. Space Sci.* **24 (3) (2021) 431–441** (the "2020" in the DOI suffix is the manuscript-processing year). Entry updated; internal key renamed `ali2020` → `ali2021`. Authors correct. |
| [20] | cyran2025 | Verified | Crossref 10.1016/j.jag.2025.104716 | First author, JAG 142, 104716 match. |
| [21] | riice2022 | Verified | DataCite 10.5281/zenodo.7539805 | Zenodo record: "Mapping of Rice Areas in Egypt using SAR Imagery", creator Renaud Mathieu, publisher Zenodo, 2022, type Report — matches the entry (RIICE technical report). |
| [22] | shi2022 | Verified | Crossref 10.3390/rs14122876 | Authors, Remote Sens. 14 (12) 2876 match. |
| [23] | alkhawaga2025 | Verified | Crossref 10.1038/s41598-025-96601-7 | Authors, Sci. Rep. 15, article 12600 match. |
| [24] | jiang2025 | Verified | Crossref 10.5194/essd-17-1781-2025; DataCite 10.5281/zenodo.13729353 | Paper: ESSD 17, 1781–1805, first author Jingling Jiang — matches. Dataset DOI resolves to the Zenodo deposit "20m Africa rice distribution map in 2023" by the same group — matches. |
| [25] | dersimonian1986 | **Corrected** | Crossref title query → 10.1016/0197-2456(86)90046-2 | Bibliographic details correct (Controlled Clin. Trials 7 (3), 177–188) but the DOI was missing; added. |
| [26] | attema1978 | Verified | Crossref 10.1029/RS013i002p00357 | Authors, Radio Sci. 13 (2), 357–364 match. |

## Residual items for the team

1. **[10] Ribbes & Le Toan (1999)** — confirm the author list against the
   publisher PDF (see table). Everything else about the entry is verified.
2. All other references are verified against their registration records as
   printed. A final proof-read of the reference list against the chosen
   journal's style (e.g., JAG's "et al." threshold and DOI format) remains a
   submission-formatting step — see `docs/SUBMISSION_CHECKLIST.md`.
