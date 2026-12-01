# DRAFT — not sent

*Draft cover letter prepared for the team's review. Bracketed items must be
confirmed by the authors before any submission. Nothing has been submitted
anywhere.*

---

Mohamed Tamer Mohamed
Communications and Information Engineering Program
Zewail City of Science and Technology
October Gardens, 6th of October City, Giza 12578, Egypt
E-mail: s-mohamed.tamer@zewailcity.edu.eg

[Date]

Professor Hassan A. Babaie
Editor-in-Chief
*Earth Science Informatics*
Department of Geosciences, Georgia State University, Atlanta, GA, USA

Dear Professor Babaie,

We submit our manuscript, "When Radar Greenness Diverges from Optical
Greenness: Early NISAR L-Band Observations over Irrigated Croplands in
the Nile Delta", for consideration in *Earth Science Informatics* as a
**methodology article**.

New Earth-observation missions now deliver systematic global data from
their first weeks of operation, but the evaluations that establish what
a new product measures in a given environment remain ad hoc: single-site
correlations against an optical index, criteria chosen after the fact,
no accounting for dependence, and no benchmark against the incumbent
sensors. Our manuscript presents a reproducible evaluation framework
that replaces that pattern, and demonstrates it on the first
agricultural season of NISAR, the NASA–ISRO L-band mission launched in
2025. The framework's five components were fixed before any multi-site
outcome was computed: a frozen analysis plan with a dated amendment
log; panel estimands on common spatial support with dependence-aware
inference and effective sample sizes; a mechanism-discrimination
battery (tests D1–D6) bound to a decision table set in advance; a
paired benchmark against Sentinel-1 on identical block-dates; and a
leave-one-site-out machine-learning added-value benchmark. The whole
framework is implemented as a scripted, public pipeline, so every
number in the article can be regenerated from the repository.

The demonstration case is a five-site, 500 m block-panel evaluation of
Provisional NISAR GCOV against Sentinel-2 NDVI in Egypt's Nile Delta
(5,748 eligible crop blocks over one summer season), spanning a
historical rice-share gradient. It yields findings of direct
consequence for NISAR agricultural products: NISAR HH/HV backscatter
tracks optical greenness within blocks at every site (pooled ρ = 0.71
and 0.63), but the dual-polarisation radar vegetation index diverges
from NDVI along the rice gradient — from −0.13 in low-rice blocks to
−0.66 in rice-dominant blocks, reversing to +0.68 at the low-rice
contrast site — so ratio indices require flooding-aware interpretation
in paddy-dominated mosaics. The pre-specified decision table supports a
substantially water-related reading at the two highest-rice sites but
matches no row pooled, and both benchmarks are reported in full,
including their null outcomes: NISAR shows no consistent advantage over
Sentinel-1 on identical support, and its early added value in this
system is mechanistic — sensitivity to water dynamics — rather than
predictive.

We believe the manuscript fits *Earth Science Informatics* because its
primary contribution is informatics: a transferable, reproducible
evaluation methodology for new-mission Earth-observation data, with the
Nile Delta study as its worked demonstration. The protocol is
sensor-agnostic and can be re-run unchanged as NISAR's Validated
products and further seasons arrive, or applied to other missions and
agricultural systems.

We confirm that this work is original, that it is not under
consideration by any other journal, and that it has not been published
previously in any form. [All authors have read and approved the
submitted version — to be confirmed by the full author team.] [The
authors declare no competing interests and received no funding for this
work — to be confirmed by all authors.] The underlying satellite
products are public (NASA Earthdata/ASF DAAC, Microsoft Planetary
Computer, NSIDC, Zenodo); all analysis code, the frozen analysis plan,
derived per-block tables and results files are openly available at
https://github.com/MohamedO6/undula-nisar-nile-delta.

Thank you for your consideration.

Yours faithfully,

Mohamed Tamer Mohamed
(on behalf of all authors)
Corresponding author
