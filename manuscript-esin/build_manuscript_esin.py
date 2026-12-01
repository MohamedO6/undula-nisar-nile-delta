#!/usr/bin/env python
"""Build the Earth Science Informatics (Springer) version of the Undula
NISAR paper: manuscript-esin/manuscript_esin.docx + manuscript_esin.md.

This is a SEPARATE build. The Elsevier-style master in manuscript/ is
never touched: this script imports the master's build module only to
reuse its OMML machinery and its frozen content blocks, then applies the
ESIN transformation (author-date citations, Springer reference style,
three-author block, framework-led abstract/introduction, a framework
description at the head of Methods, and Springer declarations).

Guideline basis: docs/ESIN_FORMAT_NOTES.md (verified live 2026-12-01).
All scientific content, numbers, frozen-criteria language and post hoc
labels carry over from the master unchanged.
"""
import csv
import importlib.util
import re
from pathlib import Path

import docx
from docx.shared import Pt, Inches, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

ROOT = Path(__file__).resolve().parent.parent
ESIN = ROOT / "manuscript-esin"
MANU = ROOT / "manuscript"

_spec = importlib.util.spec_from_file_location(
    "master_build", MANU / "build_manuscript.py")
mb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mb)

latex_omml = mb.latex_omml
LatexParser = mb.LatexParser
_fix_nary = mb._fix_nary
M = mb.M

TITLE = mb.TITLE  # Mohamed's title, kept verbatim

# ---------------------------------------------------------------------------
# Authors (fully specified per Mohamed, 2026-12-01; no placeholders)
# ---------------------------------------------------------------------------

AUTHORS = [
    # (name, affiliation numbers, email)
    ("Mohamed Tamer Mohamed", "1", "s-mohamed.tamer@zewailcity.edu.eg"),
    ("Omar Mohamed Aloush", "2", "s-omar.aloush@zewailcity.edu.eg"),
    ("Eslam Mohamed Farahat", "1", "s-eslam.farahat@zewailcity.edu.eg"),
]
AFFILIATIONS = {
    "1": ("Communications and Information Engineering Program, Zewail "
          "City of Science and Technology, October Gardens, 6th of "
          "October City, Giza 12578, Egypt"),
    "2": ("School of Computational Sciences & Artificial Intelligence, "
          "Zewail City of Science and Technology, October Gardens, 6th "
          "of October City, Giza 12578, Egypt"),
}
CORRESPONDING = "Mohamed Tamer Mohamed"

# ---------------------------------------------------------------------------
# Author-date citation data: key -> (sort surname, in-text authors, year)
# ---------------------------------------------------------------------------

CITE = {
    "rosen2025": ("Rosen", "Rosen et al.", "2025"),
    "chapman2024": ("Chapman", "Chapman et al.", "2024"),
    "shi2026": ("Shi", "Shi et al.", "2026"),
    "iirs2026": ("Indian Institute of Remote Sensing",
                 "Indian Institute of Remote Sensing", "2026"),
    "huang2021uavsar": ("Huang", "Huang et al.", "2021a"),
    "anconitano2024": ("Anconitano", "Anconitano et al.", "2024"),
    "kraatz2021": ("Kraatz", "Kraatz et al.", "2021"),
    "nihar2026": ("Nihar", "Nihar et al.", "2026"),
    "lal2025": ("Lal", "Lal et al.", "2025"),
    "letoan1997": ("Le Toan", "Le Toan et al.", "1997"),
    "ribes1999": ("Ribbes", "Ribbes and Le Toan", "1999"),
    "inoue2002": ("Inoue", "Inoue et al.", "2002"),
    "nakamura2017": ("Nakamura", "Nakamura and Moriyama", "2017"),
    "huang2021inund": ("Huang", "Huang et al.", "2021b"),
    "segami2026": ("Segami", "Segami et al.", "2026"),
    "mandal2020": ("Mandal", "Mandal et al.", "2020"),
    "veloso2017": ("Veloso", "Veloso et al.", "2017"),
    "khabbazan2019": ("Khabbazan", "Khabbazan et al.", "2019"),
    "kim2012": ("Kim", "Kim et al.", "2012"),
    "maze2025": ("Maze", "Maze et al.", "2025"),
    "ali2021": ("Ali", "Ali et al.", "2021"),
    "cyran2025": ("Cyran", "Cyran et al.", "2025"),
    "riice2022": ("Mathieu", "Mathieu et al.", "2022"),
    "shi2022": ("Shi", "Shi et al.", "2022"),
    "jiang2025": ("Jiang", "Jiang et al.", "2025"),
    "gcovspec": ("NASA", "NASA/JPL/NISAR", "2026"),
    "dersimonian1986": ("DerSimonian", "DerSimonian and Laird", "1986"),
    "attema1978": ("Attema", "Attema and Ulaby", "1978"),
    "bhogapurapu2022": ("Bhogapurapu", "Bhogapurapu et al.", "2022"),
    "asfknownissues": ("Alaska Satellite Facility",
                       "Alaska Satellite Facility", "2026"),
}

# ---------------------------------------------------------------------------
# Reference list, Springer style, alphabetical by first-author surname
# (order below IS the printed order)
# ---------------------------------------------------------------------------

REFERENCES_ESIN = [
    ("ali2021",
     "Ali AM, Savin I, Poddubskiy A, Abouelghar M, Saleh N, Abutaleb K, "
     "El-Shirbeny M, Dokukin P (2021) Integrated method for rice "
     "cultivation monitoring using Sentinel-2 data and leaf area index. "
     "Egypt J Remote Sens Space Sci 24:431–441. "
     "https://doi.org/10.1016/j.ejrs.2020.06.007"),
    ("asfknownissues",
     "Alaska Satellite Facility (2026) NISAR provisional product known "
     "issues. NISAR Data User Guide (updated 30 July 2026). "
     "https://hyp3-docs.asf.alaska.edu/nisar-docs/provisional-known-issues/"),
    ("anconitano2024",
     "Anconitano G, Kim S-B, Chapman B, Martinez J, Siqueira P, "
     "Pierdicca N (2024) Classification of crop area using PALSAR, "
     "Sentinel-1, and Planet data for the NISAR mission. Remote Sens "
     "16:1975. https://doi.org/10.3390/rs16111975"),
    ("attema1978",
     "Attema EPW, Ulaby FT (1978) Vegetation modeled as a water cloud. "
     "Radio Sci 13:357–364. https://doi.org/10.1029/RS013i002p00357"),
    ("bhogapurapu2022",
     "Bhogapurapu N, Dey S, Mandal D, Bhattacharya A, Karthikeyan L, "
     "McNairn H, Rao YS (2022) Soil moisture retrieval over croplands "
     "using dual-pol L-band GRD SAR data. Remote Sens Environ 271:112900. "
     "https://doi.org/10.1016/j.rse.2022.112900"),
    ("chapman2024",
     "Chapman B et al (2024) The NASA-ISRO SAR (NISAR) mission — "
     "validation of science measurement requirements. In: Proceedings "
     "of the IEEE International Geoscience and Remote Sensing Symposium "
     "(IGARSS) 2024, pp 6623–6627. "
     "https://doi.org/10.1109/IGARSS53475.2024.10640858"),
    ("cyran2025",
     "Cyran K et al (2025) Retrieving crop phenology at field-scale in "
     "the Nile Delta based on Sen2Like and PlanetScope data. Int J Appl "
     "Earth Obs Geoinf 142:104716. "
     "https://doi.org/10.1016/j.jag.2025.104716"),
    ("dersimonian1986",
     "DerSimonian R, Laird N (1986) Meta-analysis in clinical trials. "
     "Control Clin Trials 7:177–188. "
     "https://doi.org/10.1016/0197-2456(86)90046-2"),
    ("huang2021uavsar",
     "Huang X, Reba M, Coffin A, Runkle BRK, Huang Y, Chapman B et al "
     "(2021a) Cropland mapping with L-band UAVSAR and development of "
     "NISAR products. Remote Sens Environ 253:112180. "
     "https://doi.org/10.1016/j.rse.2020.112180"),
    ("huang2021inund",
     "Huang X et al (2021b) Rice inundation assessment using "
     "polarimetric UAVSAR data. Earth Space Sci 8:e2020EA001554. "
     "https://doi.org/10.1029/2020EA001554"),
    ("iirs2026",
     "Indian Institute of Remote Sensing (ISRO) (2026) C3 vs C4 in "
     "kharif season 2026 peak growth stages — analysis through Indian "
     "NISAR S-band data: a comparative approach. Sudoor Manthan — IIRS "
     "Science Portal. https://science.iirs.gov.in/c3-vs-c4-in-kharif-"
     "season-2026-peak-growth-stages-analysis-through-indian-nisar-"
     "s-band-data-a-comparative-approach/"),
    ("inoue2002",
     "Inoue Y, Kurosu T, Maeno H, Uratsuka S, Kozu T, "
     "Dabrowska-Zielinska K, Qi J (2002) Season-long daily measurements "
     "of multifrequency (Ka, Ku, X, C, and L) and full-polarization "
     "backscatter signatures over paddy rice field and their "
     "relationship with biological variables. Remote Sens Environ "
     "81:194–204. https://doi.org/10.1016/S0034-4257(01)00343-1"),
    ("jiang2025",
     "Jiang J et al (2025) The 20 m Africa rice distribution map of "
     "2023. Earth Syst Sci Data 17:1781–1805. "
     "https://doi.org/10.5194/essd-17-1781-2025. Dataset: "
     "https://doi.org/10.5281/zenodo.13729353"),
    ("khabbazan2019",
     "Khabbazan S, Vermunt P, Steele-Dunne S et al (2019) Crop "
     "monitoring using Sentinel-1 data: a case study from the "
     "Netherlands. Remote Sens 11:1887. "
     "https://doi.org/10.3390/rs11161887"),
    ("kim2012",
     "Kim Y, Jackson T, Bindlish R, Lee H, Hong S (2012) Radar "
     "vegetation index for estimating the vegetation water content of "
     "rice and soybean. IEEE Geosci Remote Sens Lett 9:564–568. "
     "https://doi.org/10.1109/LGRS.2011.2174777"),
    ("kraatz2021",
     "Kraatz S, Rose S, Cosh MH, Torbick N, Huang X, Siqueira P (2021) "
     "Performance evaluation of UAVSAR and simulated NISAR data for "
     "crop/noncrop classification over Stoneville, MS. Earth Space Sci "
     "8:e2020EA001363. https://doi.org/10.1029/2020EA001363"),
    ("lal2025",
     "Lal P, Singh G, Das NN, Lohman RB (2025) Validation of the NISAR "
     "multi-scale soil moisture retrieval algorithm across various "
     "spatial resolutions and landcovers using the ALOS-2 SAR data. "
     "J Remote Sens 5:0729. https://doi.org/10.34133/remotesensing.0729"),
    ("letoan1997",
     "Le Toan T, Ribbes F, Wang L-F, Floury N, Ding K-H, Kong JA, "
     "Fujita M, Kurosu T (1997) Rice crop mapping and monitoring using "
     "ERS-1 data based on experiment and modeling results. IEEE Trans "
     "Geosci Remote Sens 35:41–56. https://doi.org/10.1109/36.551933"),
    ("mandal2020",
     "Mandal D, Kumar V, Ratha D, Dey S, Bhattacharya A, "
     "Lopez-Sanchez JM, McNairn H, Rao YS (2020) Dual polarimetric "
     "radar vegetation index for crop growth monitoring using "
     "Sentinel-1 SAR data. Remote Sens Environ 247:111954. "
     "https://doi.org/10.1016/j.rse.2020.111954"),
    ("riice2022",
     "Mathieu R (IRRI), Tanta University, ESA (2022) Mapping of rice "
     "areas in Egypt using SAR imagery. RIICE technical report. "
     "Zenodo. https://doi.org/10.5281/zenodo.7539805"),
    ("maze2025",
     "Maze M, Attaher S, Taqi MO et al (2025) Enhanced agricultural "
     "land use/land cover classification in the Nile Delta using "
     "Sentinel-1 and Sentinel-2 data and machine learning. ISPRS J "
     "Photogramm Remote Sens 229:239–253. "
     "https://doi.org/10.1016/j.isprsjprs.2025.08.019"),
    ("nakamura2017",
     "Nakamura K, Moriyama T (2017) Feasibility study of paddy rice "
     "monitoring using dual polarization PALSAR data. J Remote Sens "
     "Soc Japan 37:93–104. https://doi.org/10.11440/rssj.37.93"),
    ("gcovspec",
     "NASA/JPL/NISAR (2026) Product specification document for the "
     "NISAR geocoded polarimetric covariance product, NISAR D-102274 "
     "Rev F; NISAR Provisional Geocoded Polarimetric Covariance "
     "Product (Version 1) [dataset]. NASA Alaska Satellite Facility "
     "DAAC. https://doi.org/10.5067/NIL2GCOV-P1"),
    ("nihar2026",
     "Nihar A, Verma A, Mandal D, Dell'Acqua F, Bhattacharya A (2026) "
     "Crop classification using dual-pol scattering powers from "
     "simulated NISAR L-band SAR data. IEEE J Sel Top Appl Earth Obs "
     "Remote Sens 19:9998–10012. "
     "https://doi.org/10.1109/JSTARS.2026.3672479"),
    ("ribes1999",
     "Ribbes F, Le Toan T (1999) Rice field mapping and monitoring "
     "with RADARSAT data. Int J Remote Sens 20:745–765. "
     "https://doi.org/10.1080/014311699213172"),
    ("rosen2025",
     "Rosen PA, Bawden GW, Barela P et al (2025) The NASA-ISRO SAR "
     "mission: a summary. IEEE Geosci Remote Sens Mag 13:8–34. "
     "https://doi.org/10.1109/MGRS.2025.3578258"),
    ("segami2026",
     "Segami G, Oyoshi K, Sobue S, Takeuchi W (2026) Characterizing "
     "L-band backscatter in inundated and non-inundated rice paddies "
     "for water management monitoring. Remote Sens 18:370. "
     "https://doi.org/10.3390/rs18020370"),
    ("shi2026",
     "Shi C, Zhou C, Liu C et al (2026) Preliminary overpass level "
     "assessment of early NISAR 200 m L-band soil moisture: effects of "
     "quality control and sensor depth. Remote Sens 18:3777. "
     "https://doi.org/10.3390/rs18213777"),
    ("shi2022",
     "Shi S, Ye Y, Xiao R (2022) Evaluation of food security based on "
     "remote sensing data — taking Egypt as an example. Remote Sens "
     "14:2876. https://doi.org/10.3390/rs14122876"),
    ("veloso2017",
     "Veloso A, Mermoz S, Bouvet A, Le Toan T, Planells M, "
     "Dejoux J-F, Ceschia E (2017) Understanding the temporal "
     "behavior of crops using Sentinel-1 and Sentinel-2-like data for "
     "agricultural applications. Remote Sens Environ 199:415–426. "
     "https://doi.org/10.1016/j.rse.2017.07.015"),
]

# ---------------------------------------------------------------------------
# ESIN abstract (framework-led; 150-250 words per the guidelines) and
# keywords (6, per the guidelines)
# ---------------------------------------------------------------------------

ABSTRACT_ESIN = (
    "Evaluating a new Earth-observation mission's data is usually done "
    "ad hoc: a correlation against an optical index at one site, with "
    "no pre-specified criteria, no accounting for spatial and temporal "
    "dependence, and no benchmark against the incumbent sensors the "
    "new data must complement. We present a reproducible evaluation "
    "framework that replaces that pattern — a frozen, pre-specified "
    "analysis plan; panel estimands on common spatial support with "
    "dependence-aware inference and effective sample sizes; a "
    "mechanism-discrimination battery bound to a decision table fixed "
    "in advance; a paired cross-sensor benchmark on identical "
    "block-dates; and a leave-one-site-out machine-learning "
    "added-value benchmark — implemented as a fully scripted, public "
    "pipeline. We demonstrate the framework on the first full summer "
    "season (June–October 2026) of Provisional NISAR L-band GCOV "
    "data, evaluated against Sentinel-2 NDVI at five Nile Delta "
    "sites (5,748 blocks of 500 m) spanning a historical (2023) "
    "rice-share gradient. Backscatter tracked greenness positively "
    "at every site (pooled ρ = 0.71 for HH, 0.63 for HV), but the "
    "dual-polarisation radar vegetation index diverged from NDVI "
    "along the rice gradient: −0.13 in low-rice blocks, −0.66 in "
    "rice-dominant blocks and +0.68 at the low-rice Menoufia site. "
    "The decision table supported a substantially water-related "
    "reading at the two highest-rice sites but matched no row "
    "pooled; NISAR HV showed no consistent advantage over Sentinel-1 "
    "VH on identical block-dates, and NISAR features added no "
    "consistent out-of-site predictive value. Because every step is "
    "scripted and public, the same evaluation can be re-run "
    "unchanged as Validated NISAR products and further seasons "
    "arrive."
)

KEYWORDS_ESIN = ["NISAR", "L-band SAR", "Evaluation framework",
                 "Radar vegetation index", "Nile Delta",
                 "Sentinel-1 benchmark"]

# ---------------------------------------------------------------------------
# ESIN introduction (reframed: evaluation problem first, framework as the
# lead contribution, Delta results as the demonstration). Paragraphs that
# carry over from the master introduction are reused verbatim from the
# master's own text.
# ---------------------------------------------------------------------------

_master_intro = {}
_i = [b for b in mb.BLOCKS]
_start = next(k for k, b in enumerate(_i) if b == ("h1", "1. Introduction"))
_end = next(k for k, b in enumerate(_i)
            if b == ("h1", "2. Study area and data"))
for b in _i[_start + 1:_end]:
    if b[0] == "p":
        _master_intro.setdefault("paras", []).append(b[1])
    elif b[0] == "list":
        _master_intro["list"] = b[1]
_P = _master_intro["paras"]  # [P1 divergence, P2 NISAR, P3 physics,
                              #  P4 test bed, P5 pilot+questions, P6 scope]

INTRO_ESIN = [
    ("h1", "1. Introduction"),
    ("p",
     "Earth-observation missions now begin systematic global data "
     "delivery within weeks of launch, but the evaluations that tell "
     "users what a new product actually measures in their environment "
     "lag behind, and they are methodologically uneven. The default "
     "evaluation is a case study: one site, one season, a correlation "
     "between the new signal and a familiar optical index. Such "
     "studies cannot separate the sensor's physics from the "
     "environment's confounding — in agricultural systems above all, "
     "where soil moisture, irrigation and flooding co-vary with the "
     "canopy calendar — they rarely state in advance what result "
     "would count as success, failure, or added value over the "
     "sensors already in orbit, and they almost never account for "
     "the spatial and temporal dependence that makes nominal sample "
     "sizes illusory. The result is a literature of encouraging but "
     "non-cumulative agreement statistics. What a new mission's data "
     "need is not another correlation but an evaluation protocol: "
     "pre-specified, benchmarked against incumbents on identical "
     "support, explicit about dependence and effective information, "
     "and reproducible end to end. This article presents such a "
     "framework and demonstrates it on the first agricultural season "
     "of NISAR, the newest systematic land-imaging radar mission."),
    ("p", _P[1]),  # NISAR mission and the thin actual-data record
    ("p", _P[0]),  # a radar index is not a greenness measurement
    ("p", _P[2]),  # the established L-band physics
    ("p", _P[3]),  # irrigated deltas as test bed; the Nile Delta
    ("p", _P[4]),  # pilot anomaly, design, questions Q1-Q3
    ("list", [
        "an evaluation framework for new-mission Earth-observation "
        "data in agricultural systems, assembled from five "
        "pre-specified components — a frozen analysis plan with a "
        "dated amendment log; common-support panel estimands with "
        "dependence-aware inference and effective sample sizes; a "
        "mechanism-discrimination battery (tests D1–D6) bound to a "
        "decision table fixed before outcomes were computed; a "
        "paired benchmark against the incumbent sensor on identical "
        "block-dates, in which “no added value” is accepted in "
        "advance as a reportable outcome; and a leave-one-site-out "
        "machine-learning added-value benchmark — and implemented "
        "as a fully scripted pipeline in which every number in this "
        "article is generated from public code and public data;",
        "a demonstration of the framework on actual NISAR GCOV "
        "data: a five-site panel evaluation of L-band backscatter "
        "against optical greenness — among the first for any "
        "agricultural system, and the first we have located for an "
        "arid irrigated smallholder system;",
        "a mechanism finding with direct consequences for NISAR "
        "agricultural products: the dual-pol radar vegetation "
        "index's association with greenness is organised by rice "
        "share and reverses sign at the low-rice contrast site, so "
        "ratio indices require flooding-aware interpretation in "
        "paddy-dominated mosaics; and",
        "a bounded benchmark verdict: on identical support, NISAR's "
        "early added value over Sentinel-1 in this system is "
        "mechanistic — sensitivity to the water side of the system "
        "— rather than predictive.",
    ]),
    ("p",
     _P[5] + " The framework is deliberately sensor-agnostic: each "
     "component is defined by the evaluation question it answers "
     "rather than by NISAR specifics, and the public pipeline is "
     "its reference implementation, so the same protocol can be "
     "applied to other missions, sensors and agricultural systems."),
]

# ---------------------------------------------------------------------------
# Framework description inserted at the head of Methods §3.1 (the section
# is retitled; numbering is unchanged, so all cross-references survive)
# ---------------------------------------------------------------------------

FRAMEWORK_PARAS = [
    ("p",
     "The study is organised as an evaluation framework with five "
     "components, each fixed before the multi-site outcomes were "
     "computed (analysis plan v2.0; Section 1). (i) A frozen "
     "analysis plan defines the estimands, the primary sensor track "
     "and geometry per site, the eligibility rules and the decision "
     "criteria, with a dated amendment log; nothing in the "
     "confirmatory analysis was chosen after seeing outcomes. "
     "(ii) All sensors are placed on common support — one analysis "
     "grid, one block partition, one optical mask, one "
     "date-matching rule — so that every comparison is between "
     "sensors, not between processing chains. (iii) Estimands are "
     "panel quantities with dependence-aware inference: spatial and "
     "temporal dependence are audited, effective sample sizes are "
     "reported beside nominal counts, and post hoc conservative "
     "bounds accompany the frozen intervals (Section 3.2). "
     "(iv) Mechanism claims are disciplined by a pre-specified "
     "discrimination battery (tests D1–D6) whose decision table "
     "binds the discussion in advance (Section 3.3). (v) Added "
     "value is tested, not asserted, by a paired benchmark against "
     "Sentinel-1 on identical block-dates (Section 3.4) and by a "
     "leave-one-site-out machine-learning benchmark in which a null "
     "result is a designed, reportable outcome (Section 3.5). "
     "Analyses added after the plan froze — at revision, or in "
     "response to the audits reported here — are labelled post hoc "
     "wherever they appear, and the frozen criteria are applied "
     "exactly as written."),
    ("p",
     "The framework is implemented as a scripted pipeline "
     "(catalogue, optical, Sentinel-1 and NISAR processing; panel "
     "construction; pooled analysis; benchmarks; product-maturity "
     "check) in the project's public repository, which also holds "
     "the frozen plan, the derived per-block tables and the results "
     "files behind every number reported below (see Code "
     "availability). Panel construction follows component (ii) of "
     "the framework, as follows."),
]

# ---------------------------------------------------------------------------
# Declarations (Springer "Statements and Declarations"). The author
# contributions implement Mohamed's equal-division instruction: the three
# authors share seven CRediT roles identically; the first author
# additionally carries Writing - original draft and Project
# administration; the second Data curation and Software; the third Data
# curation and Visualization - nine role credits each. No Funding
# acquisition (no funding) and no Supervision role.
# ---------------------------------------------------------------------------

CONTRIBUTIONS = (
    "The three authors contributed equally to this work. "
    "Conceptualization: Mohamed Tamer Mohamed, Omar Mohamed Aloush, "
    "Eslam Mohamed Farahat; Methodology: Mohamed Tamer Mohamed, Omar "
    "Mohamed Aloush, Eslam Mohamed Farahat; Investigation: Mohamed "
    "Tamer Mohamed, Omar Mohamed Aloush, Eslam Mohamed Farahat; "
    "Validation: Mohamed Tamer Mohamed, Omar Mohamed Aloush, Eslam "
    "Mohamed Farahat; Formal analysis: Mohamed Tamer Mohamed, Omar "
    "Mohamed Aloush, Eslam Mohamed Farahat; Resources: Mohamed Tamer "
    "Mohamed, Omar Mohamed Aloush, Eslam Mohamed Farahat; Data "
    "curation: Omar Mohamed Aloush, Eslam Mohamed Farahat; Software: "
    "Omar Mohamed Aloush; Visualization: Eslam Mohamed Farahat; "
    "Writing – original draft: Mohamed Tamer Mohamed; Project "
    "administration: Mohamed Tamer Mohamed; Writing – review and "
    "editing: Mohamed Tamer Mohamed, Omar Mohamed Aloush, Eslam "
    "Mohamed Farahat. All authors read and approved the final "
    "manuscript."
)

DATA_AVAILABILITY_ESIN = (
    "All analysis code, the frozen analysis plan (v2.0) with its "
    "amendment log, the derived per-block tables, the results files "
    "behind every number in this article, and the figure and table "
    "generation scripts are available in the project's public "
    "repository: https://github.com/MohamedO6/undula-nisar-nile-delta. "
    "NISAR GCOV products are available from NASA Earthdata (ASF DAAC); "
    "Sentinel-1 RTC and Sentinel-2 products from the Microsoft "
    "Planetary Computer; SMAP SPL3SMP_E from the NSIDC DAAC; the "
    "Africa Rice Map 2023 from Zenodo (https://doi.org/10.5281/"
    "zenodo.13729353); and ESA WorldCover 2021 from the WorldCover "
    "portal."
)

CODE_AVAILABILITY_ESIN = (
    "The complete evaluation pipeline — catalogue, optical, "
    "Sentinel-1 and NISAR processing; panel construction; pooled "
    "analysis; the paired and machine-learning benchmarks; the "
    "product-maturity check; and the figure and table generation "
    "scripts — together with the frozen analysis plan (v2.0) and its "
    "amendment log, is publicly available at "
    "https://github.com/MohamedO6/undula-nisar-nile-delta."
)

DECLARATIONS = [
    ("h1", "Statements and Declarations"),
    ("pb", "Funding", "No funding was received for conducting this study."),
    ("pb", "Competing interests",
     "The authors have no relevant financial or non-financial "
     "interests to disclose."),
    ("pb", "Author contributions", CONTRIBUTIONS),
    ("pb", "Data availability", DATA_AVAILABILITY_ESIN),
    ("pb", "Code availability", CODE_AVAILABILITY_ESIN),
]


# ---------------------------------------------------------------------------
# Block transformation: master BLOCKS -> ESIN BLOCKS
# ---------------------------------------------------------------------------

def build_esin_blocks():
    blocks = []
    src = mb.BLOCKS
    i_intro = next(k for k, b in enumerate(src)
                   if b == ("h1", "1. Introduction"))
    i_s2 = next(k for k, b in enumerate(src)
                if b == ("h1", "2. Study area and data"))
    i_ack = next(k for k, b in enumerate(src)
                 if b == ("h1", "Acknowledgements"))

    blocks.extend(src[:i_intro])
    blocks.extend(INTRO_ESIN)
    mid = [list(b) for b in src[i_s2:i_ack]]

    # Narrative citations: "X et al. ⟦key⟧" -> "X et al. ⟦N:key⟧"
    for b in mid:
        for j, part in enumerate(b):
            if isinstance(part, str):
                part = part.replace("et al. ⟦cyran2025⟧",
                                    "et al. ⟦N:cyran2025⟧")
                part = part.replace("et al. ⟦anconitano2024⟧",
                                    "et al. ⟦N:anconitano2024⟧")
                b[j] = part
            elif isinstance(part, list):
                b[j] = [s.replace("et al. ⟦cyran2025⟧",
                                  "et al. ⟦N:cyran2025⟧")
                        .replace("et al. ⟦anconitano2024⟧",
                                 "et al. ⟦N:anconitano2024⟧")
                        for s in part]

    # §3.1: retitle + framework paragraphs ahead of panel construction
    for k, b in enumerate(mid):
        if b[0] == "h2" and b[1].startswith("3.1."):
            b[1] = "3.1. The evaluation framework and panel construction"
            mid[k + 1:k + 1] = [list(p) for p in FRAMEWORK_PARAS]
            break
    blocks.extend(tuple(b) for b in mid)

    # Acknowledgements carry over; Data availability is replaced by the
    # Springer declarations (which include data + code availability).
    blocks.extend(src[i_ack:i_ack + 2])
    blocks.extend(DECLARATIONS)
    return blocks


BLOCKS_ESIN = build_esin_blocks()

# ---------------------------------------------------------------------------
# Author-date citation rendering
# ---------------------------------------------------------------------------

CITE_RE_ESIN = re.compile(r"⟦(N:)?([a-z0-9,]+)⟧")
MATH_RE = re.compile(r"§(.*?)§", re.S)


def cite_parenthetical(keys):
    items = []
    for k in keys.split(","):
        surname, authors, year = CITE[k]
        items.append((surname, year, f"{authors} {year}"))
    items.sort(key=lambda t: (t[0], t[1]))
    return "(" + "; ".join(t[2] for t in items) + ")"


def cite_narrative_year(key):
    return "(" + CITE[key][2] + ")"


def render_text_plain(text):
    """Render a content string to plain text with author-date cites."""
    def sub(m):
        if m.group(1):
            return cite_narrative_year(m.group(2))
        return cite_parenthetical(m.group(2))
    return CITE_RE_ESIN.sub(sub, text)


def fill_para_esin(p, text, bold_prefix=None):
    """Fill paragraph p; text may contain ⟦cite⟧, ⟦N:cite⟧, §latex§."""
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
        p.add_run(" ")
    pieces = re.split(r"(⟦N?:?[a-z0-9,]+⟧|§.*?§)", text, flags=re.S)
    for piece in pieces:
        if not piece:
            continue
        if piece.startswith("⟦"):
            inner = piece[1:-1]
            if inner.startswith("N:"):
                p.add_run(cite_narrative_year(inner[2:]))
            else:
                p.add_run(cite_parenthetical(inner))
        elif piece.startswith("§"):
            p._p.append(latex_omml(piece[1:-1]))
        else:
            p.add_run(piece)
    return p


# ---------------------------------------------------------------------------
# DOCX renderer (fresh Springer-style document; the Elsevier template of
# the master is not used)
# ---------------------------------------------------------------------------

def _setup_styles(doc):
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(10)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.15
    for name, size in (("Heading 1", 13), ("Heading 2", 11.5),
                       ("Heading 3", 10.5)):
        s = doc.styles[name]
        s.font.name = "Times New Roman"
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.color.rgb = None
    doc.styles["Heading 3"].font.italic = True


def add_display_equation_esin(doc, latex, number):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.autofit = False
    c0, c1 = tbl.rows[0].cells
    c0.width = Emu(5401310)
    c1.width = Emu(330200)
    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    omp = M("oMathPara")
    pr = M("oMathParaPr")
    jc = M("jc")
    jc.set(f"{{{mb.M_NS}}}val", "center")
    pr.append(jc)
    omp.append(pr)
    om = M("oMath")
    for el in LatexParser(latex).parse():
        om.append(el)
    _fix_nary(om)
    omp.append(om)
    p0._p.append(omp)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.add_run(f"({number})")
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        '<w:tblBorders %s><w:top w:val="nil"/><w:left w:val="nil"/>'
        '<w:bottom w:val="nil"/><w:right w:val="nil"/>'
        '<w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
        % nsdecls("w")
    )
    tblPr.append(borders)
    return tbl


def add_figure_esin(doc, png_path, caption_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(png_path), width=Inches(6.0))
    cap = doc.add_paragraph()
    # Springer: "Fig. N" bold, no punctuation after the number
    m = re.match(r"(Fig\. \d+)\.\s+(.*)", caption_text, flags=re.S)
    if m:
        r = cap.add_run(m.group(1))
        r.bold = True
        cap.add_run(" ")
        fill_para_esin(cap, m.group(2))
    else:
        fill_para_esin(cap, caption_text)
    return cap


def add_table_esin(doc, csv_path, caption_text):
    cap = doc.add_paragraph()
    m = re.match(r"(Table \d+)\.\s+(.*)", caption_text, flags=re.S)
    if m:
        r = cap.add_run(m.group(1))
        r.bold = True
        cap.add_run(" ")
        fill_para_esin(cap, m.group(2))
    else:
        fill_para_esin(cap, caption_text)
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    tbl = doc.add_table(rows=len(rows), cols=len(rows[0]))
    tbl.style = doc.styles["Table Grid"]
    tbl.autofit = True
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.rows[ri].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            if ri == 0:
                r.bold = True
    return tbl


def build_docx(path):
    doc = docx.Document()
    _setup_styles(doc)

    # Title
    p = doc.add_paragraph()
    r = p.add_run(TITLE)
    r.bold = True
    r.font.size = Pt(16)

    # Authors with affiliation superscripts
    p = doc.add_paragraph()
    for i, (name, aff, _email) in enumerate(AUTHORS):
        if i:
            p.add_run(", ")
        p.add_run(name)
        r = p.add_run(aff)
        r.font.superscript = True

    # Affiliations
    for num in sorted(AFFILIATIONS):
        p = doc.add_paragraph()
        r = p.add_run(num)
        r.font.superscript = True
        p.add_run(AFFILIATIONS[num])

    # Corresponding author + e-mails
    p = doc.add_paragraph()
    r = p.add_run("Corresponding author: ")
    r.bold = True
    p.add_run(CORRESPONDING)
    p = doc.add_paragraph()
    r = p.add_run("E-mail addresses: ")
    r.bold = True
    p.add_run("; ".join(f"{email} ({name})" for name, _a, email in AUTHORS))

    # Abstract + keywords
    p = doc.add_paragraph()
    r = p.add_run("Abstract")
    r.bold = True
    doc.add_paragraph(ABSTRACT_ESIN)
    p = doc.add_paragraph()
    r = p.add_run("Keywords: ")
    r.bold = True
    p.add_run("; ".join(KEYWORDS_ESIN))

    eq_no = 0
    for block in BLOCKS_ESIN:
        kind = block[0]
        if kind == "h1":
            doc.add_paragraph(block[1], style="Heading 1")
        elif kind == "h2":
            doc.add_paragraph(block[1], style="Heading 2")
        elif kind == "p":
            pp = doc.add_paragraph()
            fill_para_esin(pp, block[1])
        elif kind == "pb":
            pp = doc.add_paragraph()
            fill_para_esin(pp, block[2], bold_prefix=block[1])
        elif kind == "list":
            for item in block[1]:
                pp = doc.add_paragraph(style="List Bullet")
                fill_para_esin(pp, item)
        elif kind == "eq":
            eq_no += 1
            add_display_equation_esin(doc, block[1], eq_no)
        elif kind == "fig":
            add_figure_esin(doc, MANU / "figures" / block[1], block[2])
        elif kind == "table":
            add_table_esin(doc, MANU / "tables" / block[1], block[2])
        else:
            raise ValueError(kind)

    # References (alphabetical, Springer style)
    doc.add_paragraph("References", style="Heading 1")
    for _key, ref in REFERENCES_ESIN:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.add_run(ref)

    cp = doc.core_properties
    cp.title = TITLE
    cp.author = "; ".join(a[0] for a in AUTHORS)
    doc.save(str(path))
    _apply_layout_fix(path)
    return eq_no


# ---------------------------------------------------------------------------
# Markdown mirror
# ---------------------------------------------------------------------------

def md_text_esin(text):
    text = render_text_plain(text)
    return MATH_RE.sub(lambda m: "$" + m.group(1) + "$", text)


def build_md(path):
    lines = []
    lines.append(f"# {TITLE}")
    lines.append("")
    lines.append(", ".join(
        f"{name}<sup>{aff}</sup>" for name, aff, _e in AUTHORS))
    lines.append("")
    for num in sorted(AFFILIATIONS):
        lines.append(f"<sup>{num}</sup>{AFFILIATIONS[num]}")
        lines.append("")
    lines.append(f"Corresponding author: {CORRESPONDING}")
    lines.append("")
    lines.append("E-mail addresses: " + "; ".join(
        f"{email} ({name})" for name, _a, email in AUTHORS))
    lines.append("")
    lines.append("## Abstract")
    lines.append("")
    lines.append(ABSTRACT_ESIN)
    lines.append("")
    lines.append("**Keywords:** " + "; ".join(KEYWORDS_ESIN))
    lines.append("")
    for block in BLOCKS_ESIN:
        kind = block[0]
        if kind == "h1":
            lines.append(f"## {block[1]}")
        elif kind == "h2":
            lines.append(f"### {block[1]}")
        elif kind == "p":
            lines.append(md_text_esin(block[1]))
        elif kind == "pb":
            lines.append(f"**{block[1]}** " + md_text_esin(block[2]))
        elif kind == "list":
            for item in block[1]:
                lines.append(f"- {md_text_esin(item)}")
        elif kind == "eq":
            lines.append("$$" + block[1] + "$$")
        elif kind == "fig":
            lines.append(f"![{block[2][:40]}...](../manuscript/figures/{block[1]})")
            lines.append("")
            lines.append(md_text_esin(block[2]))
        elif kind == "table":
            lines.append(md_text_esin(block[2]))
            lines.append("")
            with open(MANU / "tables" / block[1], newline="",
                      encoding="utf-8") as f:
                rows = list(csv.reader(f))
            lines.append("| " + " | ".join(rows[0]) + " |")
            lines.append("| " + " | ".join("---" for _ in rows[0]) + " |")
            for row in rows[1:]:
                lines.append("| " + " | ".join(row) + " |")
        lines.append("")
    lines.append("## References")
    lines.append("")
    for _key, ref in REFERENCES_ESIN:
        lines.append(ref)
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Layout normalisation (requested by Mohamed, 2026-12-01): ONE font —
# Times New Roman — for all text; uniform 2.54 cm (1 inch) margins;
# all text black except hyperlink runs, which keep their normal blue.
# Applied at package level after save, because the python-docx default
# template leaks Calibri/Cambria theme fonts and theme colours (steel
# blue Heading/Caption character styles, Courier, accent colours)
# through styles.xml/docDefaults/theme parts that the style setup
# above does not reach. OMML runs are left untouched: Word renders
# equations with its own math font (Cambria Math), which is equation
# rendering, not body layout.
# ---------------------------------------------------------------------------

import zipfile

from lxml import etree as _etree

_W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
_A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
_LAYOUT_FONT = "Times New Roman"
_LAYOUT_BLACK = "000000"
_MARGIN_TWIPS = "1440"  # 2.54 cm = 1 inch, in twentieths of a point
_MATH_TAGS = {"{%s}oMath" % _M_NS, "{%s}oMathPara" % _M_NS}
_RPR_ORDER = [
    "rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps",
    "strike", "dstrike", "outline", "shadow", "emboss", "imprint",
    "noProof", "snapToGrid", "vanish", "webHidden", "color", "spacing",
    "w", "kern", "position", "sz", "szCs", "highlight", "u", "effect",
    "bdr", "shd", "fitText", "vertAlign", "rtl", "cs", "em", "lang",
    "eastAsianLayout", "specVanish", "oMath",
]


def _wq(tag):
    return "{%s}%s" % (_W_NS, tag)


def _force_font_el(rfonts):
    for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        rfonts.attrib.pop(_wq(a), None)
    for a in ("ascii", "hAnsi", "eastAsia", "cs"):
        rfonts.set(_wq(a), _LAYOUT_FONT)


def _blacken_color_el(color):
    color.set(_wq("val"), _LAYOUT_BLACK)
    for a in ("themeColor", "themeTint", "themeShade"):
        color.attrib.pop(_wq(a), None)


def _style_is_hyperlink(style):
    sid = (style.get(_wq("styleId")) or "").lower()
    name = style.find(_wq("name"))
    val = (name.get(_wq("val")) or "").lower() if name is not None else ""
    return sid == "hyperlink" or val == "hyperlink"


def _rpr_insert(rpr, el):
    """Insert el into an rPr at its schema-correct position."""
    order = {t: i for i, t in enumerate(_RPR_ORDER)}
    idx = order.get(el.tag.rsplit("}", 1)[-1], len(order))
    for pos, child in enumerate(rpr):
        if order.get(child.tag.rsplit("}", 1)[-1], len(order)) > idx:
            rpr.insert(pos, el)
            return
    rpr.append(el)


def _fix_styles_part(root):
    for rf in root.iter(_wq("rFonts")):
        _force_font_el(rf)
    protected = set()
    for s in root.iter(_wq("style")):
        if _style_is_hyperlink(s):
            for c in s.iter(_wq("color")):
                protected.add(id(c))
    for c in root.iter(_wq("color")):
        if id(c) not in protected:
            _blacken_color_el(c)
    # docDefaults: guarantee an explicit black default text colour
    rpr = root.find("%s/%s/%s" % (_wq("docDefaults"), _wq("rPrDefault"),
                                  _wq("rPr")))
    if rpr is not None and rpr.find(_wq("color")) is None:
        col = _etree.Element(_wq("color"))
        col.set(_wq("val"), _LAYOUT_BLACK)
        _rpr_insert(rpr, col)


def _fix_theme_part(root):
    for scheme_tag in ("majorFont", "minorFont"):
        scheme = root.find(".//{%s}%s" % (_A_NS, scheme_tag))
        if scheme is None:
            continue
        for slot in ("latin", "ea", "cs"):
            el = scheme.find("{%s}%s" % (_A_NS, slot))
            if el is not None:
                el.set("typeface", _LAYOUT_FONT)


def _fix_document_part(root):
    for pg in root.iter(_wq("pgMar")):
        for a in ("top", "right", "bottom", "left"):
            pg.set(_wq(a), _MARGIN_TWIPS)
    for r in root.iter(_wq("r")):
        if any(a.tag in _MATH_TAGS for a in r.iterancestors()):
            continue  # OMML internals: Word's math rendering, untouched
        ancestors = list(r.iterancestors())
        in_link = any(a.tag == _wq("hyperlink") for a in ancestors)
        rpr = r.find(_wq("rPr"))
        if rpr is None:
            rpr = _etree.Element(_wq("rPr"))
            r.insert(0, rpr)
        rf = rpr.find(_wq("rFonts"))
        if rf is None:
            rf = _etree.Element(_wq("rFonts"))
            _rpr_insert(rpr, rf)
        _force_font_el(rf)
        rstyle = rpr.find(_wq("rStyle"))
        link_styled = (rstyle is not None and
                       (rstyle.get(_wq("val")) or "").lower() == "hyperlink")
        if not in_link and not link_styled:
            col = rpr.find(_wq("color"))
            if col is None:
                col = _etree.Element(_wq("color"))
                _rpr_insert(rpr, col)
            _blacken_color_el(col)


def _apply_layout_fix(docx_path):
    import shutil
    import tempfile

    docx_path = Path(docx_path)
    src = zipfile.ZipFile(docx_path)
    tmp = tempfile.NamedTemporaryFile(suffix=".docx", delete=False,
                                      dir=str(docx_path.parent))
    tmp_path = Path(tmp.name)
    tmp.close()
    doc_parts = ("word/document.xml",)
    with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as out:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename in ("word/styles.xml",
                                 "word/stylesWithEffects.xml"):
                root = _etree.fromstring(data)
                _fix_styles_part(root)
                data = _etree.tostring(root, xml_declaration=True,
                                       encoding="UTF-8", standalone=True)
            elif item.filename == "word/theme/theme1.xml":
                root = _etree.fromstring(data)
                _fix_theme_part(root)
                data = _etree.tostring(root, xml_declaration=True,
                                       encoding="UTF-8", standalone=True)
            elif item.filename in doc_parts or re.match(
                    r"word/(header|footer|footnotes|endnotes)\d*\.xml$",
                    item.filename):
                root = _etree.fromstring(data)
                _fix_document_part(root)
                data = _etree.tostring(root, xml_declaration=True,
                                       encoding="UTF-8", standalone=True)
            out.writestr(item, data)
    src.close()
    shutil.move(str(tmp_path), str(docx_path))


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

def _layout_issues(z):
    """Check the layout normalisation in the built package: fonts,
    text colours and section margins."""
    issues = []
    fonts, colors = set(), set()
    # blue values carried by a Hyperlink character style are allowed
    sty_root = _etree.fromstring(z.read("word/styles.xml"))
    link_blues = set()
    for s in sty_root.iter(_wq("style")):
        if _style_is_hyperlink(s):
            for c in s.iter(_wq("color")):
                link_blues.add(c.get(_wq("val")))
    for part in ("word/document.xml", "word/styles.xml"):
        root = _etree.fromstring(z.read(part))
        for rf in root.iter(_wq("rFonts")):
            for a in ("ascii", "hAnsi", "eastAsia", "cs"):
                v = rf.get(_wq(a))
                if v:
                    fonts.add(v)
            for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme",
                      "cstheme"):
                if rf.get(_wq(a)):
                    issues.append(f"theme font ref survives in {part}")
        for c in root.iter(_wq("color")):
            colors.add(c.get(_wq("val")))
    bad_fonts = fonts - {_LAYOUT_FONT, "Cambria Math"}
    if bad_fonts:
        issues.append(f"non-Times text fonts present: {sorted(bad_fonts)}")
    bad_colors = colors - {_LAYOUT_BLACK, "auto"} - link_blues
    if bad_colors:
        issues.append(f"non-black text colours present: "
                      f"{sorted(bad_colors)}")
    doc_root = _etree.fromstring(z.read("word/document.xml"))
    for pg in doc_root.iter(_wq("pgMar")):
        for a in ("top", "right", "bottom", "left"):
            if pg.get(_wq(a)) != _MARGIN_TWIPS:
                issues.append(f"margin {a} = {pg.get(_wq(a))} twips "
                              f"(expect {_MARGIN_TWIPS})")
    print(f"layout: fonts={sorted(fonts)} colours={sorted(colors)} "
          f"hyperlink blues={sorted(link_blues)}")
    return issues


def verify(docx_path, md_path):
    import zipfile

    z = zipfile.ZipFile(docx_path)
    xml = z.read("word/document.xml").decode("utf-8")
    n_omath = xml.count("<m:oMath>") + xml.count("<m:oMath ")
    n_omathpara = xml.count("<m:oMathPara>")
    n_blip = xml.count("<a:blip")
    n_tbl = xml.count("<w:tbl>")
    d = docx.Document(str(docx_path))
    words = 0
    for p in d.paragraphs:
        words += len(p.text.split())
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    words += len(p.text.split())
    md = md_path.read_text(encoding="utf-8")
    abs_words = len(ABSTRACT_ESIN.split())
    issues = []
    issues.extend(_layout_issues(z))
    if "[Co-authors to be added]" in md or "[Co-authors to be added]" in xml:
        issues.append("co-author placeholder still present")
    for name, _a, email in AUTHORS:
        if name not in md:
            issues.append(f"author missing from md: {name}")
        if email not in md:
            issues.append(f"e-mail missing from md: {email}")
    if abs_words < 150 or abs_words > 250:
        issues.append(f"abstract out of 150-250 range: {abs_words}")
    if len(KEYWORDS_ESIN) < 4 or len(KEYWORDS_ESIN) > 6:
        issues.append(f"keyword count out of 4-6 range: {len(KEYWORDS_ESIN)}")
    if len(REFERENCES_ESIN) != 30:
        issues.append(f"reference count != 30: {len(REFERENCES_ESIN)}")
    refkeys = {k for k, _r in REFERENCES_ESIN}
    if refkeys != set(CITE):
        issues.append("reference keys != citation keys")
    # every citation key used in the ESIN blocks must be renderable
    used = set()
    for b in BLOCKS_ESIN:
        for part in b[1:]:
            texts = part if isinstance(part, list) else [part]
            for t in texts:
                if isinstance(t, str):
                    for m in CITE_RE_ESIN.finditer(t):
                        used.update(m.group(2).split(","))
    missing = used - set(CITE)
    if missing:
        issues.append(f"citation keys without CITE entry: {missing}")
    uncited = set(CITE) - used
    if uncited:
        issues.append(f"references never cited in ESIN text: {uncited}")
    # Spelling/prohibited scans cover the body only: the reference list
    # reproduces published titles verbatim (e.g. "modeling results",
    # "temporal behavior", "Validation of the NISAR ... algorithm"),
    # which the master's own audit adjudicated as non-issues.
    low = md.split("## References")[0].lower()
    for form in mb.US_FORMS:
        if form in low:
            issues.append(f"US spelling form present: {form!r}")
    for phrase in mb.PROHIBITED:
        if phrase.lower() in low:
            issues.append(f"Prohibited phrase present: {phrase!r}")
    print(f"m:oMath elements: {n_omath} (oMathPara: {n_omathpara})")
    print(f"embedded figures (a:blip): {n_blip}")
    print(f"tables (w:tbl): {n_tbl} (expect 5 data + 11 equation = 16)")
    print(f"total words (docx, incl. tables): {words}")
    print(f"ESIN abstract words: {abs_words} (guideline: 150-250)")
    print(f"keywords: {len(KEYWORDS_ESIN)} (guideline: 4-6)")
    print(f"references: {len(REFERENCES_ESIN)}")
    print("issues:", issues if issues else "none")
    return issues


def main():
    docx_path = ESIN / "manuscript_esin.docx"
    md_path = ESIN / "manuscript_esin.md"
    neq = build_docx(docx_path)
    build_md(md_path)
    print(f"display equations: {neq}")
    issues = verify(docx_path, md_path)
    if issues:
        raise SystemExit(f"Verification failed: {issues}")


if __name__ == "__main__":
    main()
