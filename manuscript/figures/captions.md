# Figure captions (drafts for the manuscript)

Fig. 1. Study sites in the Nile Delta. Rectangles show the five 20 × 20 km
analysis windows (S0 Kafr El Sheikh, S1 Dakahlia, S2 Damietta, S3 Beheira,
S4 Menoufia), each annotated with its 2023 rice share (fraction of window
area, Africa Rice Map 2023; Jiang et al., 2025). The coastline and the
Rosetta and Damietta Nile branches are schematic; site positions are the
frozen window centres of Analysis Plan v2.0.

Fig. 2. Seasonal trajectories of regional (window-median) NISAR γ⁰ HH and
HV (dB, left axis) and matched Sentinel-2 NDVI (right axis) on the primary
NISAR track of each site (129_A at S0, S1, S3 and S4; 007_D at S2),
summer 2026 (10 dates per site; 9 at S2). Points are medians over the
site crop panel on the common optical mask. The shaded band marks the D3
rice-flooding window of the Cyran et al. (2025) calendar (planting
15 May ± 15 days); flooding precedes the first acquisition, so the window
is left-censored and only the earliest acquisitions fall inside it.

Fig. 3. Forest plot of the primary estimand E1 — the within-block
temporal association between NISAR backscatter and NDVI (per-block
Spearman ρ between a block's seasonal backscatter series and its NDVI
series, summarised per site by a Fisher-z random-effects estimate with
95% confidence interval). (a) HH, (b) HV, (c) RVI = 4·HV/(HH+HV), computed from linear γ⁰. Site
panels rest on 318–1,488 crop-panel blocks per site (Table 2); diamonds
show the DerSimonian–Laird pooled estimate across the five sites
(k = 5). HH and HV track NDVI positively at every site, whereas the RVI
association is negative at the four rice-growing sites and positive at
the low-rice contrast site S4.

Fig. 4. The RVI anomaly follows the rice gradient. (a) Pooled D1 test:
random-effects RVI–NDVI Spearman ρ by block rice stratum (2023 rice
share of the 500 m block), pooled across all five sites — rice-dominant
(≥ 50% rice; n = 1,080 blocks), mixed (n = 1,422) and low-rice
(n = 3,229); error bars are 95% confidence intervals. (b) Per-site E1
RVI–NDVI random-effects ρ (95% confidence interval) against the site
rice share (fraction of window area, 2023 map). The anomaly strengthens
monotonically with block-level rice share in (a); at site level the
low-rice contrast site S4 (Menoufia) reverses sign, while S3 (Beheira) remains
strongly negative despite a low site-mean rice share.

Fig. 5. Paired Sentinel-1 benchmark: per-block paired Fisher-z
difference in Spearman ρ (NISAR HV minus Sentinel-1 VH, each against
NDVI) computed on identical block-dates, with 95% bootstrap confidence
intervals (2 km super-block bootstrap, 2,000 replicates). Positive
values favour NISAR. (a) Confirmatory variant restricted to each site's
primary Sentinel-1 geometry (relative orbit 58 ascending; orbit 131 at
S3): estimable only at S2 and S3, because the ascending Sentinel-1 pass
is nearly anti-phased with the NISAR cadence at the other sites;
pooled difference +0.067 [0.015, 0.122] over 1,406 paired blocks.
(b) All-processed-dates sensitivity: pooled difference
−0.031 [−0.054, −0.006] over 2,738 paired blocks. S1 is not estimable
in either variant (only 2 of 10 optical dates shared). The two variants
bracket zero: there is no consistent NISAR cross-polarisation advantage
over Sentinel-1 for this estimand.

Fig. 6. Machine-learning benchmark (leave-one-site-out cross-validation,
five folds; 139,662 common-support block-dates). Feature sets:
A = Sentinel-1 only, B = NISAR only, C = Sentinel-1 + NISAR,
D = C + confounders (SMAP soil moisture, ERA5 precipitation and
temperature, 2023 rice share, day of year). (a, b) Paired fold-mean
changes in R² and RMSE for the NDVI-anomaly target when NISAR features
are added to Sentinel-1 (C − A) and when confounders are added (D − C),
for ridge regression and histogram gradient boosting (HGB). Adding NISAR
changes R² by −0.017 (ridge) and +0.060 (HGB); adding confounders
changes R² by +0.167 (ridge) and +0.150 (HGB). (c) Grouped permutation
importance (ΔRMSE, mean ± s.d. across folds) of the full model (D, HGB):
confounders 0.030, Sentinel-1 0.021, NISAR 0.008. (d) The
first-difference target is near-null for both models (all R² ≈ 0–0.08).
