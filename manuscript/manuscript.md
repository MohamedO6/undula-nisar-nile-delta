# Seasonal Agreement Between NISAR L-Band Backscatter and Optical Greenness in the Nile Delta: A Five-Site Panel Study

Mohamed Tamer Mohamed<sup>1,*</sup>, [Co-authors to be added]

<sup>1</sup>Communications and Information Engineering Program, Zewail City of Science and Technology, October Gardens, 6th of October City, Giza 12578, Egypt

\* Corresponding author. E-mail address: s-mohamed.tamer@zewailcity.edu.eg (Mohamed Tamer Mohamed).

## Abstract

The NASA–ISRO Synthetic Aperture Radar (NISAR) mission began systematic L-band land imaging in 2025, yet its agricultural value is barely evaluated, and never in an arid, fully irrigated smallholder system. We evaluate agreement between NISAR L-band backscatter and optical greenness at five 20 × 20 km sites in Egypt's Nile Delta, spanning a rice-share gradient (2023 site means 0.07–0.44). Using Provisional GCOV for a single summer season (June–October), we built 500 m block panels (5,748 eligible crop blocks; 9–10 acquisitions per site) and estimated within-block Spearman associations with Sentinel-2 NDVI. Co- and cross-polarised backscatter tracked NDVI positively at every site (pooled random-effects ρ = 0.71 for HH, 0.63 for HV), surviving removal of block and site-date effects. The dual-pol radar vegetation index behaved as a function of rice share, not greenness alone: pooled across block strata it strengthened from −0.13 (low-rice) to −0.66 (rice-dominant), while at site level it reversed sign at low-rice Menoufia (+0.68), where HV was the strongest channel. SMAP soil moisture attenuated the HH coefficient by 54–67% at the two highest-rice sites but only 3% pooled: a pre-specified decision table matched its moisture-driven row at those sites, no row pooled, bounding the mechanism claim to flooded-rice settings. On identical block-dates, NISAR HV showed no consistent advantage over Sentinel-1 VH, and in leave-one-site-out benchmarks NISAR features added no consistent predictive value beyond Sentinel-1; SMAP/ERA5 covariates added more (ΔR² +0.15 to +0.17). NISAR L-band seasonality here is real but, in flooded rice, substantially water-related; ratio indices from other regimes need caution.

**Keywords:** NISAR; L-band SAR; Nile Delta; NDVI; Flooded rice; Soil moisture; Sentinel-1 benchmark

## 1. Introduction

The NASA–ISRO Synthetic Aperture Radar (NISAR) mission, launched on 30 July 2025, images the Earth's land and ice surfaces systematically at L-band (24 cm wavelength) on ascending and descending passes with a 12-day exact repeat [1]. Crop monitoring is among its primary objectives, and its science requirements include a cropland-area measurement capability that pre-launch studies were designed to anticipate [2]. The peer-reviewed record based on actual NISAR data is nevertheless still thin: the most prominent early-product evaluation available at the time of writing is a soil-moisture assessment over United States networks [3], while agricultural preparation for the mission has rested on proxies — ALOS-2, UAVSAR and Sentinel-1 — over cropland in the United States, Japan and Canada [4–8]. Whether conclusions drawn from those proxies survive contact with the real sensor, in agricultural regimes the proxies never covered, is an open question.

The physics that NISAR brings to cropland is not new. Flooded rice has a characteristic rising radar response driven by wave–vegetation–water interaction — double-bounce scattering between vertical stems and the water surface — established with ERS-1 data and modelling three decades ago [9,10]. Season-long scatterometer measurements over paddy rice showed fresh biomass best correlated with L-band HH and cross-polarised backscatter [11], and dual-polarisation PALSAR observations documented scattering-mechanism switching within the season, with double-bounce dominating the vegetative and reproductive stages before direct canopy scattering takes over at grain filling [12]. L-band inundation beneath a canopy is detectable precisely because surface and double-bounce physics, not volume scattering, carry the flooded signal [13,14]. Ratio indices built from dual-polarisation data, including the radar vegetation index (RVI), inherit all of this physics: they mix canopy structure and surface moisture by construction, and the dual-pol RVI was already the weakest of several indices tested against canopy variables at C-band [15]. At C-band, Sentinel-1 time series track crop phenology through a combination of soil and canopy contributions, and cross/co-polarisation ratios partly suppress, but do not remove, the soil-moisture influence [16,17].

The Nile Delta is a stringent and so far unexamined test bed for this physics. It is arid, fully irrigated from Nile canals, and cultivated in small, fragmented smallholder fields; summer cropping is dominated by rice, maize and cotton, and rice — the Delta's only major standing-water crop — is administratively restricted to designated northern governorates, creating a real north–south rice gradient. Delta remote sensing is active but optical-led and classification-led: Sentinel-1/2 machine-learning land-use mapping [18], Sentinel-2 rice monitoring in Kafr El Sheikh [19], field-scale phenology retrieval from fused optical series [20], operational Sentinel-1 rice-area mapping [21] and national food-security assessment [22]. No published study located by our audit evaluates NISAR — or any L-band time series — against optical greenness in this system, and none benchmarks radar sensors against each other on identical spatial and temporal support. Throughout, we treat NDVI as an independent comparator, never as truth: proxy work for NISAR itself found NDVI ineffective as crop ground truth [6], and this study has no field measurements for the 2026 season (Section 2.5).

A pilot analysis of the first NISAR season at one Delta site (Kafr El Sheikh; eight matched dates) found HV and HH backscatter rising with NDVI (Spearman ρ = 0.667 and 0.762) but the dual-pol RVI anti-correlating with NDVI at ρ = −0.976, because HH rose faster (≈ +4.2 dB) than HV (≈ +3.0 dB) into peak season. That anomaly — a vegetation index falling as greenness peaks — is the mechanistic question this study is designed to discriminate, not merely to replicate. We therefore analyse five Delta sites chosen as a contrast design along the rice gradient, under an analysis plan frozen before the multi-site outcomes were computed, and ask three questions. (Q1) Does NISAR L-band HH/HV γ⁰ seasonal change agree with optical greenness within fields' neighbourhoods across sites and the summer 2026 season? (Q2) What does NISAR add over Sentinel-1 C-band over the same blocks and dates? (Q3) How much of the backscatter seasonality is consistent with soil moisture, irrigation and flooding rather than canopy volume, and can the negative RVI–NDVI association be explained by scattering physics? The contributions are:

- a five-site panel evaluation of actual NISAR GCOV backscatter against optical greenness — among the first for any agricultural system, and the first we have located for an arid irrigated smallholder system — with dependence-aware inference and effective sample sizes;
- a pre-specified mechanism discrimination (tests D1–D6 with a binding decision table) of the RVI anomaly, organised by a block-level rice-share gradient;
- a paired Sentinel-1 benchmark on identical block-dates, in which “no added value” was accepted in advance as a reportable outcome; and
- a pre-specified machine-learning added-value benchmark with leave-one-site-out cross-validation, reported with the same prominence whether positive or null.

Two scope statements belong in the open rather than in a limitations afterthought. The NISAR product analysed is the Provisional GCOV release, and the study covers a single summer season (June–October 2026); both facts condition every claim below, and Section 4.7 shows that no like-for-like comparison against the later Validated product is possible for this season. The analysis plan (v2.0) was frozen internally, with a dated amendment log, before any outcome at the four expansion sites was computed; it is a pre-specified plan, not an external pre-registration.

## 2. Study area and data

### 2.1. Study area

The five study sites are 20 × 20 km windows in the Nile Delta (Fig. 1, Table 1). S0 Kafr El Sheikh (31.10°N, 30.95°E) is the pilot site: a rice-heavy old-clay plain in a governorate reported to contribute about 30% of Egypt's rice production [23]. S1 Mansoura–Belqas, Dakahlia (31.08°N, 31.42°E), is the deliberate replication pair to S0 — old lands, rice-dominant, on the Damietta branch. S2 Kafr Saad–Faraskur, Damietta (31.28°N, 31.70°E), is the water-and-salinity end-member, including the Lake Manzala shore, aquaculture ponds and coastal saline soils. S3 Damanhur–Nubaria fringe, Beheira (30.95°N, 30.42°E), crosses from old alluvial clay to reclaimed sandy soils within one window, at the lowest window rice share of the five sites (0.068). S4 Shibin El Kom–Quesna, Menoufia (30.62°N, 30.95°E), at the Delta apex, is the low-rice contrast: dominated by non-rice summer crops, with no paddy flooding stage; its window-mean 2023 rice share is 0.089, so we describe it throughout as low-rice, not rice-free, and analyse the contrast as a gradient. Window-mean rice shares (2023 map, fraction of window area) span 0.443 (S0), 0.333 (S1), 0.184 (S2), 0.068 (S3) and 0.089 (S4). All five windows are fully irrigated; summer rainfall is negligible, so water-input contrasts between sites concern flooding practice and drainage context, not rain-fed versus irrigated agriculture. Delta fields are small and fragmented (commonly around or below one feddan, 0.42 ha), which motivates the 500 m block — an aggregate of many fields — as the analysis unit (Section 3.1).

![Fig. 1. Study sites in the Nile Delta. R...](figures/fig1_study_area.png)

Fig. 1. Study sites in the Nile Delta. Rectangles show the five 20 × 20 km analysis windows (S0 Kafr El Sheikh, S1 Dakahlia, S2 Damietta, S3 Beheira, S4 Menoufia), each annotated with its 2023 rice share (fraction of window area, Africa Rice Map 2023 [24]). The coastline and the Rosetta and Damietta Nile branches are schematic; site positions are the frozen window centres of the analysis plan.

### 2.2. NISAR GCOV

NISAR data are Level-2 Geocoded Covariance (GCOV) products, Provisional V1 (CRID P05023), dual-polarisation HH/HV, obtained through NASA Earthdata (ASF). The γ⁰ HH and HV layers were average-resampled from the native GCOV grid onto the 50 m analysis grid (EPSG:32636) shared with the optical and Sentinel-1 processing, and summarised per block as medians over the common mask (Section 3.1). Processed acquisitions span 23 June to 21 October 2026. One primary track per site — selected by coverage only (most processed dates; ties toward ascending) — carries all confirmatory estimands: 129_A (10 dates) at S0, S1, S3 and S4, and 007_D (9 dates) at S2; the remaining processed tracks (028_A at all five sites; 007_D at the four sites where it is not the primary track) are retained for sensitivity analyses only and are never pooled into headline estimands, because incidence-angle and pass-direction differences would otherwise alias into apparent seasonality. Incidence angles over the windows lie in the mission's Background Land range of approximately 33–47°.

### 2.3. Optical NDVI

Optical greenness is the normalised difference vegetation index from Sentinel-2 surface reflectance,

$$\mathrm{NDVI}=\frac{\mathrm{NIR}-\mathrm{Red}}{\mathrm{NIR}+\mathrm{Red}}$$

computed on the same 50 m grid and summarised as block medians on the common mask. The common mask is Sentinel-2-based: pixels valid on at least 80% of a site's optical dates (45–75 dates per site; Table 1). Radar dates were matched to the nearest unused optical date within ±4 days, by date and quality only, following the pilot study's rule; no lag search was performed. Every primary-track radar date at every site was matched (49 of 49), with realised gaps of at most 2 days (median 1; Supplementary Table S18). (The pilot used Landsat 8/9 NDVI; the expansion's primary optical source is Sentinel-2, and the Landsat-source panel at S0 is retained as a provenance sensitivity.)

### 2.4. Sentinel-1

Sentinel-1 radiometrically terrain-corrected γ⁰ (VV and VH) was processed through the same pipeline — same 50 m grid, same blocks, same common mask, same matching rule — so that the benchmark of Section 3.4 compares sensors, not processing chains. Because the processed series mixes pass directions across dates, the confirmatory benchmark is restricted to one primary geometry per site, again chosen by coverage only: relative orbit 58 ascending (25–26 dates) at S0, S1, S2 and S4, and relative orbit 131 ascending (26 dates) at S3. The as-processed all-dates series is reported alongside as a labelled sensitivity. NISAR HH/HV and Sentinel-1 VV/VH are not interchangeable channels — frequency, incidence, resolution, noise floor and processing all differ — and no claim below rests on treating them as such.

### 2.5. Triangulated reference data and confounders

No field measurements exist for summer 2026 at any site, and official summer-2026 crop statistics will not be published until late 2027. The study therefore uses published layers strictly as triangulated reference data — for stratification, timing and covariates — and never as ground truth. Block rice shares come from the 20 m Africa Rice Map 2023 [24] (reported average classification accuracy >85%); the variable is named rice_share_2023 throughout, is a stratification prior subject to field rotation, and supports rice-gradient statements only — it cannot identify maize or cotton, which appear below only as part of a non-rice mixture. ESA WorldCover 2021 v200 supplies static per-block land-cover shares used for the cropland mask and the non-crop control panels; it is a land-cover product, not a crop map. Soil moisture is SMAP SPL3SMP_E v006 (9 km), used strictly as a site-date covariate — 4–9 pixel centres fall in each window (6, 9, 6, 4 and 6 at S0–S4), the daily value is the morning overpass where available and the afternoon overpass otherwise, and no block-level moisture claim is made from it. Weather covariates are ERA5 daily precipitation (summed over the 12 days preceding each acquisition) and 2 m temperature, obtained via the Open-Meteo Archive route; in this fully irrigated system precipitation is a background covariate, not a measure of water input, and irrigation itself is not observed at block level. Phenological timing is anchored to the published field-derived Delta crop calendar of Cyran et al. [20] (rice planted 15 May, harvested 10 October; maize 1 May–10 August; ±15-day tolerance), transferred from El Gharbia fields observed in 2017–2022 and used with that tolerance stated.

## 3. Methods

### 3.1. Panel construction and common support

Each window is divided into 1,600 fixed blocks of 500 × 500 m. A block enters a site's eligible crop panel if at least 50% of its area is WorldCover cropland, at least 50% of the block lies inside the common mask, and at least 80% of its in-mask pixels are valid on at least 80% of matched dates; block-dates with valid fraction below 0.5 are excluded, and per-block correlations require at least four matched dates (per-variable analysed block counts can fall slightly below the panel count where a block's series is constant or incomplete; Table 2). The base mask is common to all sensors; sensor- and date-specific validity is intersected with it, so contributing pixels are not claimed to be identical beyond that rule. The resulting panels (Table 1) comprise 1,468 (S0), 318 (S1), 1,188 (S2), 1,488 (S3) and 1,286 (S4) blocks — 5,748 blocks and 56,292 block-dates in total. S1's panel is much the smallest: its Sentinel-2 common mask covers only 22.6% of the window (the pre-specified ≥80%-of-dates rule applied to a cloudy window), a limitation carried into Section 5.4 rather than repaired by relaxing the rule after outcomes were known. Water/aquaculture and urban blocks are excluded from the crop panel but retained as the pre-specified non-crop control panels of test D5.

Table 1. Study sites and data inventory. Rice share is the fraction of the window area mapped as rice in the Africa Rice Map 2023 [24]; common-mask coverage is the percentage of the 20 × 20 km window covered by the Sentinel-2 common mask (pixels valid on ≥80% of dates). Crop-panel blocks are the eligible 500 m blocks of the frozen analysis plan.

| Site | Area | Centre | Rice share 2023 | Common-mask coverage (%) | Optical dates (Sentinel-2) | NISAR primary track | NISAR primary-track dates | Sentinel-1 primary geometry | Sentinel-1 dates (primary geometry / all processed) | Crop-panel blocks | Crop-panel block-dates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | Kafr El Sheikh | 31.10°N, 30.95°E | 0.443 | 99.7 | 75 | 129_A | 10 | relative orbit 58, ascending | 25 / 51 | 1468 | 14680 |
| S1 | Dakahlia (Mansoura–Belqas) | 31.08°N, 31.42°E | 0.333 | 22.6 | 73 | 129_A | 10 | relative orbit 58, ascending | 26 / 29 | 318 | 3180 |
| S2 | Damietta (Kafr Saad–Faraskur) | 31.28°N, 31.70°E | 0.184 | 82.9 | 45 | 007_D | 9 | relative orbit 58, ascending | 26 / 29 | 1188 | 10692 |
| S3 | Beheira (Damanhur–Nubaria fringe) | 30.95°N, 30.42°E | 0.068 | 98.5 | 45 | 129_A | 10 | relative orbit 131, ascending | 26 / 77 | 1488 | 14880 |
| S4 | Menoufia (Shibin El Kom–Quesna) | 30.62°N, 30.95°E | 0.089 | 100.0 | 75 | 129_A | 10 | relative orbit 58, ascending | 25 / 51 | 1286 | 12860 |

### 3.2. Estimands and inference

The primary estimand (E1) is the within-block temporal association: for each block $b$ and radar variable $x$, the Spearman rank correlation $\rho_b$ between the block's seasonal series of $x$ and its NDVI series over matched dates. The radar variables are γ⁰ HH and HV (dB) and the dual-pol radar vegetation index, computed per block-date from block-median linear γ⁰,

$$\mathrm{RVI}=\frac{4\sigma^{\circ}_{HV}}{\sigma^{\circ}_{HH}+\sigma^{\circ}_{HV}}$$

RVI is a monotone transform of the cross-polarised share of total power; RVI, the HV/HH ratio and HH−HV (dB) are one evidence family, not independent confirmations, and are reported as such. With ranks $r_i$ and $s_i$ of the two series within a block of $n_b$ dates,

$$\rho_b=\frac{\sum_{i=1}^{n_b}(r_i-\bar{r})(s_i-\bar{s})}{\sqrt{\sum_{i=1}^{n_b}(r_i-\bar{r})^2\sum_{i=1}^{n_b}(s_i-\bar{s})^2}}$$

Site summaries are the median $\rho_b$ (with a 2 km super-block bootstrap 95% confidence interval, 2,000 replicates, seed 20261130) and a DerSimonian–Laird random-effects summary on the Fisher-z scale,

$$z_b=\mathrm{arctanh}(\rho_b)=\frac{1}{2}\ln\frac{1+\rho_b}{1-\rho_b}$$

where the between-block variance is estimated as [25]

$$\tau^2=\max\left\{0,\frac{Q-(k-1)}{\sum_i w_i-\frac{\sum_i w_i^2}{\sum_i w_i}}\right\}$$

and pooled estimates use weights $w_i^{*}=1/(v_i+\tau^2)$,

$$\hat{\theta}=\frac{\sum_i w_i^{*}\theta_i}{\sum_i w_i^{*}}$$

The pooled five-site estimand applies the same random-effects machinery across sites (k = 5), reporting τ², I² and Cochran's Q; a block-level random-effects summary over all blocks is a sensitivity. No null-hypothesis significance tests are reported in this article: confirmatory statements rest on the pre-specified effect-size criteria of the decision table (Section 3.3) and on interval estimates. Because every block shares its site's seasonal cycle, ordinary E1 cannot by itself separate block-level agreement from two seasonal curves moving together. The double-anomaly estimand therefore removes both block means and site-date medians from radar and NDVI before correlation,

$$\tilde{x}_{bt}=x_{bt}-\bar{x}_{b\cdot}-\bar{x}_{\cdot t}+\bar{x}_{\cdot\cdot}$$

and is reported alongside E1 for every variable. Secondary estimands are E2, the regional association of site-median series (descriptive; its sample size is the number of dates), E3, the between-block spatial association within each date, and E4, the first-difference association,

$$\Delta x_{bt}=x_{bt}-x_{b,t-1}$$

computed within the primary track only. Raw block-date counts are never presented as sample sizes: for every estimand we report the number of dates, blocks and block-dates together with an effective sample size. Temporal ESS per block follows the AR(1) design effect on the NDVI series,

$$T_{\mathrm{eff}}=T\frac{1-\hat{\rho}_1}{1+\hat{\rho}_1}$$

and panel ESS is reported as blocks × mean $T_{\mathrm{eff}}$. The inferential hierarchy was fixed in the frozen plan: the pooled E1 family (HH, HV, RVI) is primary; the double-anomaly, benchmark and D-test families are confirmatory secondaries; all remaining results are exploratory. Effect sizes and intervals lead; no site ranking is attached to small differences.

### 3.3. Discriminating tests D1–D6 and the decision table

Six tests, specified in advance, discriminate among three physical accounts of the seasonal signal: canopy volume scattering (H-VOL), surface/soil-moisture scattering (H-SURF), and stem–water double-bounce in flooded rice (H-DB). All quantities are dual-pol: no Freeman–Durden decomposition and no Cloude–Pottier parameters can be computed from HH/HV data, and none is claimed.

- D1 — Ratio trajectories by stratum. RVI–NDVI association within rice-dominant (rice_share_2023 ≥ 0.5), mixed (0.2–0.5) and low-rice (< 0.2) block strata, per site and pooled. H-VOL requires RVI to rise with NDVI in non-rice strata; the pilot pattern replicated only in rice strata supports H-DB; replicated everywhere it supports a general HH-led account.
- D2 — Moisture attenuation. A mixed model NDVI ~ HV + HH (block random intercepts) is refitted with SMAP soil moisture, antecedent precipitation, rice share and the HV × rice interaction added; the attenuation of the HH coefficient,

$$A_{HH}=\frac{\beta_{HH}^{\mathrm{unadj}}-\beta_{HH}^{\mathrm{adj}}}{\beta_{HH}^{\mathrm{unadj}}}$$

is bootstrapped over 2 km super-blocks (60 replicates per site, 24 pooled; Supplementary Table S8). The model is fitted with statsmodels MixedLM, and covariates with no within-season variation at a site are dropped from that site's adjusted fit. D2 is an attenuation/consistency test at site-date resolution: soil moisture may be a confounder, a mediator, or another radar outcome, and attenuation is not proof of mediation (Section 5.4).

- D3 — Flooding window. In rice-dominant blocks, the HH excess (residual after the pooled NDVI model) inside the Cyran-calendar flooding window is contrasted with outside it, under the frozen window and ±15-day shifts, without selecting the most favourable shift. Rice planting (15 May) precedes the first acquisition (23 June), so the test is left-censored and is interpreted as bounded consistency only.
- D4 — Band comparison. The paired Sentinel-1 benchmark of Section 3.4, read mechanistically: convergent L- and C-band ratio behaviour weakens an L-band-specific penetration account; divergence in rice strata supports it.
- D5 — Non-crop controls. RVI trajectories over open-water/aquaculture and urban blocks should show no NDVI coupling; seasonal structure there triggers investigation of processing or moisture artefacts. Controls are diagnostics, not a binary veto.
- D6 — Water-cloud model term shares. The water-cloud model [26] is fitted per stratum and polarisation,

$$\sigma^{\circ}=A\,W\cos\theta\left(1-\tau^2\right)+\tau^2\left(C+D\,m_s\right),\qquad \tau^2=\exp\left(\frac{-2BW}{\cos\theta}\right)$$

with $W$ proxied by NDVI, $m_s$ the SMAP soil moisture and $\cos\theta=0.8$ fixed (≈37°). Fitted vegetation- and soil-term shares at peak season are reported with the explicit caveat that the model is weakly identified when NDVI proxies vegetation water content (Section 5.4).

The decision table binding the discussion was fixed in advance. Row 1 (RVI falls only in rice strata; HH excess in the flooding window; partial attenuation) concludes a double-bounce/surface contribution in flooded rice superimposed on a volume signal elsewhere. Row 2 (RVI falls in all strata including the low-rice contrast site; $A_{HH}\geq 0.5$; water-cloud soil term dominant) concludes that the seasonal L-band signal is substantially soil-moisture/irrigation-driven and NDVI agreement is partly a shared-seasonality artefact, to be reported as such. Row 3 (RVI rises in non-rice strata and falls only in rice; $\beta_{HV}$ robust to soil-moisture adjustment) confirms volume scattering for dryland crops with rice as the exception. Row 4 (D5 controls fail) suspends all mechanism claims. The table is applied per site and pooled, exactly as written; if no row matches, conclusions are bounded accordingly.

### 3.4. Paired Sentinel-1 benchmark

The benchmark is paired, not parallel. For each site, NISAR HV and Sentinel-1 VH per-block Spearman coefficients against NDVI are computed on identical block-dates — the same block, the same matched optical date, the eligible crop panel — and summarised as the mean paired Fisher-z difference (positive favours NISAR) with a 2 km super-block bootstrap 95% confidence interval (1,000 replicates per site; the pooled interval of Section 4.5 uses 2,000). The confirmatory variant restricts Sentinel-1 to the primary geometry of Section 2.4; the all-dates variant is the sensitivity. A site or variant is reported as not estimable when the frozen pairing rule leaves fewer than ten paired blocks with at least four shared matched dates each (at S1 only two of the ten optical dates were shared).

### 3.5. Machine-learning added-value benchmark

A secondary, pre-specified benchmark asks whether NISAR features carry out-of-sample predictive information about NDVI dynamics beyond Sentinel-1 and confounders. Targets are the within-block NDVI anomaly and the NDVI first difference; raw NDVI level is never a target, because it is dominated by static block identity. Feature groups are Sentinel-1 (VV, VH, VV−VH, C-band RVI), NISAR (HH, HV, HH−HV, RVI) and confounders (SMAP soil moisture, 12-day ERA5 precipitation and temperature, rice_share_2023, day of year), combined in an ablation ladder: A = Sentinel-1 only, B = NISAR only, C = A + B, D = C + confounders. A NISAR date enters only if it has both an optical match (±4 days) and a Sentinel-1 match (±6 days), so all ablations are compared on identical rows (139,662 common-support block-dates). Models are ridge regression and histogram gradient boosting (scikit-learn 1.9.1, fixed hyperparameters, seed 20261130). Leave-one-site-out cross-validation is primary — the held-out site is entirely unseen — with spatially blocked folds over 2 km super-blocks as a secondary scheme; random row-wise cross-validation is prohibited, and imputation and scaling are fitted inside training folds only. Headline contrasts are the paired per-fold ΔRMSE and ΔR² for C − A and D − C; grouped permutation importance is computed on held-out folds only and is exploratory and non-causal. A null result for C − A is a designed, reportable outcome.

### 3.6. Product maturity check

Because the main analysis uses Provisional GCOV, the frozen plan specified a maturity sensitivity check: search the Validated collection (NISAR_L2_GCOV_V1, CRID P05036) for the S0 primary track on the final Provisional acquisition date (129_A, 21 October 2026); failing that, test whether any Validated granule shares track and date with any processed Provisional granule, in which case the pair would be processed through identical machinery and per-block HH/HV differences reported. If no like-for-like pair exists, the consequence is recorded as a limitation (Section 4.7).

## 4. Results

### 4.1. Seasonal trajectories

Regional (crop-panel-median) trajectories on the primary track repeat the pilot's inverted-U shape at all five sites (Fig. 2). At S0, median HH rose from −8.8 dB on 23 June to −4.5 dB on 10 August (+4.3 dB) and fell back to −8.6 dB by 21 October, while HV rose from −18.9 dB to −15.7 dB (+3.2 dB) over the same interval; NDVI peaked at 0.48 on 10 August. The co-polarised channel thus again grew faster than the cross-polarised channel into peak season: HH−HV widened from 10.2 dB in late June to a maximum of 11.2 dB on 10 August — a differential of about 1.1 dB — before narrowing to 9.3 dB in late October, and the regional RVI fell from 0.36 to 0.26 at peak greenness before recovering to 0.43. The same qualitative pattern — HH-led growth, a mid-season RVI minimum — appears in the regional series of S1, S3 and (more weakly) S2, but not at S4, where HV grew more than three times as much as HH (+3.5 vs +1.0 dB) and the regional RVI rose to its seasonal maximum at peak greenness (Section 4.3). The rice-flooding window of the reference calendar precedes the first acquisition at every site, so the earliest observations already fall after transplanting (Fig. 2).

![Fig. 2. Seasonal trajectories of regiona...](figures/fig2_seasonal_trajectories.png)

Fig. 2. Seasonal trajectories of regional (crop-panel-median) NISAR γ⁰ HH and HV (dB, left axis) and matched Sentinel-2 NDVI (right axis) on the primary NISAR track of each site (129_A at S0, S1, S3 and S4; 007_D at S2), summer 2026 (10 dates per site; 9 at S2). Points are medians over the site crop panel on the common optical mask. The shaded band marks the D3 rice-flooding window of the Cyran et al. [20] calendar (planting 15 May ± 15 days); flooding precedes the first acquisition, so the window is left-censored and only the earliest acquisitions fall inside it.

### 4.2. Within-block agreement with NDVI

Within-block temporal agreement (E1) is positive for both γ⁰ channels at every site (Fig. 3, Table 2). Random-effects site estimates for HV range from 0.52 (S2) to 0.77 (S4); for HH from 0.46 (S2) to 0.83 (S3). HH exceeds HV at S0, S1 and S3 (0.80 vs 0.59; 0.70 vs 0.57; 0.83 vs 0.65), the channels are comparable at S2 (0.46 vs 0.52), and the ordering reverses at low-rice S4, where HV (0.77) is the strongest channel in the study and HH falls to 0.67. Pooled across the five sites, E1 is 0.71 [0.57, 0.82] for HH and 0.63 [0.52, 0.72] for HV, with moderate between-site heterogeneity (τ² = 0.08 and 0.03 on the Fisher-z scale). A block-level sensitivity over all blocks (n = 5,731–5,747 by variable) gives nearly identical pooled values (HH 0.73 [0.73, 0.74], HV 0.65 [0.64, 0.65], RVI −0.32 [−0.34, −0.30]). Heterogeneity on the I² scale is saturated for the pooled estimands (99.6–100.0%, with Cochran's Q between 902 and 8,483; Supplementary Table S6), an expected artefact of the very small within-site standard errors that thousands of blocks per site produce; τ² is therefore the interpretable heterogeneity scale. Excluding any single site in turn moves the pooled E1 estimates only within 0.68–0.76 for HH, 0.59–0.66 for HV and −0.57 to −0.21 for RVI, and the pooled double-anomaly RVI within −0.26 to −0.04 (Supplementary Table S17); no single site drives the pooled conclusions.

![Fig. 3. Forest plot of the primary estim...](figures/fig3_forest_e1.png)

Fig. 3. Forest plot of the primary estimand E1 — the within-block temporal association between NISAR backscatter and NDVI (per-block Spearman ρ between a block's seasonal backscatter series and its NDVI series, summarised per site by a Fisher-z random-effects estimate with 95% confidence interval). (a) HH, (b) HV, (c) RVI = 4·HV/(HH+HV), computed from linear γ⁰. Site panels rest on 318–1,488 crop-panel blocks per site (Table 2); diamonds show the DerSimonian–Laird pooled estimate across the five sites (k = 5). HH and HV track NDVI positively at every site, whereas the RVI association is negative at the four rice-growing sites and positive at the low-rice contrast site S4.

The double-anomaly estimand, which removes block means and site-date medians from both series, attenuates but does not remove the agreement: pooled double-anomaly ρ is 0.53 [0.42, 0.64] for HH and 0.47 [0.34, 0.58] for HV, and it remains positive at every site for both channels. The association is therefore not only two shared seasonal curves: blocks that green earlier or more strongly than their site's median trajectory also backscatter more. First-difference associations (E4) tell the same story at the acquisition-to-acquisition scale (HV: 0.27–0.66 across sites; HH: 0.24–0.70), with RVI first differences negative at the rice sites (−0.46 to −0.07) and positive at S4 (+0.58). The between-block spatial estimand E3 is, by contrast, weak and inconsistent: median within-date spatial ρ across dates ranges from −0.19 to +0.42 for HV and is near zero at several sites, so greener blocks within a site are not systematically the stronger-backscattering blocks on a given date. Effective sample sizes discipline these statements: NDVI lag-1 autocorrelation of 0.50–0.72 leaves only 1.7–3.0 effective dates per block, and panel ESS ranges from 641 (S1) to 3,607 (S2) effective block-date contrasts (Table 2).

Table 2. E1 within-block temporal association between NISAR backscatter and NDVI, per site and pooled. ρ is the per-block Spearman coefficient across the block's matched dates; site summaries are the median and the DerSimonian–Laird random-effects (RE) estimate on the Fisher-z scale. Double-anomaly values remove block and site-date effects. $T_{\mathrm{eff}}$ is the effective number of independent dates per block under an AR(1) model; panel ESS = blocks × $T_{\mathrm{eff}}$. Pooled rows are random-effects meta-analyses across the five sites (k = 5). Super-block bootstrap confidence intervals for the site medians are tabled in Supplementary Table S2.

| Site | Variable | Blocks | Block-dates | E1 median rho | E1 random-effects rho | E1 RE 95% CI | Double-anomaly RE rho | Double-anomaly RE 95% CI | NDVI lag-1 autocorr. | Mean T_eff per block | Panel ESS (blocks x T_eff) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | HV | 1468 | 14680 | 0.600 | 0.590 | [0.575, 0.604] | 0.491 | [0.470, 0.511] | 0.724 | 1.66 | 2434 |
| S0 | HH | 1467 | 14680 | 0.817 | 0.802 | [0.793, 0.811] | 0.690 | [0.674, 0.705] | 0.724 | 1.66 | 2434 |
| S0 | RVI | 1457 | 14680 | -0.818 | -0.717 | [-0.740, -0.693] | -0.455 | [-0.479, -0.430] | 0.724 | 1.66 | 2434 |
| S1 | HV | 318 | 3180 | 0.551 | 0.571 | [0.538, 0.601] | 0.227 | [0.168, 0.284] | 0.678 | 2.02 | 641 |
| S1 | HH | 318 | 3180 | 0.709 | 0.703 | [0.681, 0.724] | 0.428 | [0.378, 0.475] | 0.678 | 2.02 | 641 |
| S1 | RVI | 318 | 3180 | -0.709 | -0.567 | [-0.632, -0.495] | -0.204 | [-0.264, -0.142] | 0.678 | 2.02 | 641 |
| S2 | HV | 1187 | 10692 | 0.533 | 0.521 | [0.503, 0.539] | 0.373 | [0.346, 0.400] | 0.504 | 3.04 | 3607 |
| S2 | HH | 1187 | 10692 | 0.467 | 0.457 | [0.437, 0.477] | 0.411 | [0.385, 0.437] | 0.504 | 3.04 | 3607 |
| S2 | RVI | 1187 | 10692 | -0.300 | -0.232 | [-0.267, -0.197] | -0.126 | [-0.157, -0.094] | 0.504 | 3.04 | 3607 |
| S3 | HV | 1488 | 14880 | 0.650 | 0.652 | [0.641, 0.664] | 0.523 | [0.506, 0.541] | 0.645 | 2.15 | 3204 |
| S3 | HH | 1485 | 14880 | 0.833 | 0.826 | [0.818, 0.834] | 0.609 | [0.588, 0.629] | 0.645 | 2.15 | 3204 |
| S3 | RVI | 1483 | 14880 | -0.714 | -0.660 | [-0.682, -0.637] | -0.254 | [-0.285, -0.223] | 0.645 | 2.15 | 3204 |
| S4 | HV | 1286 | 12860 | 0.770 | 0.773 | [0.765, 0.782] | 0.652 | [0.637, 0.666] | 0.666 | 2.02 | 2599 |
| S4 | HH | 1286 | 12860 | 0.673 | 0.675 | [0.663, 0.686] | 0.486 | [0.467, 0.505] | 0.666 | 2.02 | 2599 |
| S4 | RVI | 1286 | 12860 | 0.685 | 0.677 | [0.666, 0.689] | 0.392 | [0.370, 0.414] | 0.666 | 2.02 | 2599 |
| Pooled | HV |  |  |  | 0.631 | [0.523, 0.719] | 0.466 | [0.341, 0.576] |  |  |  |
| Pooled | HH |  |  |  | 0.713 | [0.568, 0.815] | 0.534 | [0.415, 0.636] |  |  |  |
| Pooled | RVI |  |  |  | -0.336 | [-0.819, 0.425] | -0.133 | [-0.450, 0.214] |  |  |  |

### 4.3. The RVI anomaly and the rice gradient

The pilot's anomaly replicates at panel scale and organises itself along the rice gradient (Fig. 4). Site E1 estimates for RVI are −0.72 (S0), −0.57 (S1), −0.23 (S2) and −0.66 (S3) — but +0.68 at low-rice S4, where the RVI association is as strongly positive as the rice sites' are negative, and where the double-anomaly RVI also reverses (+0.39, against −0.13 to −0.46 elsewhere). The pooled RVI estimate (−0.34) is correspondingly uninformative on its own: its 95% interval [−0.82, 0.42] spans zero and between-site heterogeneity is very large (τ² = 0.84), because the sign of the quantity is site-dependent. The pooled D1 stratification resolves the pattern: across all five sites, the RVI–NDVI random-effects ρ is −0.66 [−0.69, −0.62] in rice-dominant blocks (n = 1,080), −0.41 [−0.45, −0.37] in mixed blocks (n = 1,422) and −0.13 [−0.17, −0.10] in low-rice blocks (n = 3,229) — a monotone gradient in block-level rice share. Within sites, the same ordering holds at S0, S1 and S2 (Table 3). Two qualifications matter. First, S3 breaks the site-level pattern: despite the lowest window rice share (0.068), its RVI association is strongly negative (−0.66), and even its low-rice stratum is negative (−0.65 on 1,305 blocks), so block rice share does not explain everything — S3's soil and land-history contrast (old clay to reclaimed sand) is a candidate contributor that our layers describe only as a geographic proxy. Second, RVI computed as the median of per-pixel RVI rather than from block-median γ⁰ gives the same sign and similar magnitude at S0 (regional ρ = −0.95 under both aggregation orders), so the anomaly is not an artefact of aggregation order.

![Fig. 4. The RVI anomaly follows the rice...](figures/fig4_rice_gradient.png)

Fig. 4. The RVI anomaly follows the rice gradient. (a) Pooled D1 test: random-effects RVI–NDVI Spearman ρ by block rice stratum (2023 rice share of the 500 m block), pooled across all five sites — rice-dominant (≥50% rice; n = 1,080 blocks), mixed (n = 1,422) and low-rice (n = 3,229); error bars are 95% confidence intervals. (b) Per-site E1 RVI–NDVI random-effects ρ (95% confidence interval) against the site rice share (fraction of window area, 2023 map). The anomaly strengthens monotonically with block-level rice share in (a); at site level the low-rice contrast site S4 (Menoufia) reverses sign, while S3 (Beheira) remains strongly negative despite a low site-mean rice share.

### 4.4. Mechanism tests and the decision table

Table 3 collects D1–D6 and the decision-table outcome per site and pooled. For D2, adjusting the HH coefficient for SMAP soil moisture, antecedent precipitation, rice share and the HV × rice interaction attenuates it by 0.54 [0.48, 0.60] at S0 and 0.67 [0.32, 0.84] at S1 — both above the pre-specified 50% criterion — by 0.31 [0.27, 0.36] at S3, and not at all in the pooled fit (0.03 [−0.01, 0.05] over 34,012 block-dates), because S2's adjustment moves the coefficient the other way (−1.49 [−2.38, −0.98]: at the coastal site, covariate adjustment strengthens the HH association). At S4 the attenuation ratio is not interpretable (62.6 with an interval spanning [−39, 58]) because the unadjusted HH coefficient is near zero; we report it as unstable rather than as a value. The HV coefficient does not attenuate in the pooled fit (it increases after adjustment), satisfying the decision table's HV-robustness check. For D3, the HH excess inside the flooding window is negative at the rice sites and pooled (−1.27 dB; −0.95 dB and −1.45 dB under −15-day and +15-day window shifts, respectively): there is no positive flooding-window HH excess of the kind a simple stem–water double-bounce lead would predict — a bounded statement, since the window is left-censored and the excess is defined relative to a pooled NDVI model. D5 controls pass at every site: non-crop RVI trajectories are confined to narrow ranges (urban regional range 0.07–0.10; the few water blocks at S2, 0.18) with no NDVI coupling of the crop panel's kind, so no processing artefact is indicated. D6 water-cloud fits return soil-term dominance for HV at peak season in every stratum (pooled soil share 0.60–0.74; per site 0.62–0.99), but several fits sit at parameter bounds, so D6 is recorded as weakly identified and is used only as consistency evidence.

Applied exactly as written, the decision table matches Row 2 at S0 and at S1 individually: at the two highest-rice sites, the seasonal L-band signal is substantially soil-moisture/irrigation-driven and the NDVI agreement is partly a shared-seasonality artefact — reported here as the table's conclusion, with the D2 caveat of Section 5.4. At S2, S3 and S4 no row matches, and — decisively — the pooled five-site table also matches no row: the pooled checks record RVI falling in all pooled strata (true), HV robustness (true), water-cloud soil dominance (true) and passing controls (true), but neither the ≥50% pooled attenuation nor a flooding-window HH excess. The S0 result therefore does not generalise into a Delta-wide Row-2 claim, and the mechanism language of Section 5 is bounded accordingly: what generalises is the rice-gradient dependence of the RVI anomaly (D1), not the attenuation magnitude.

Table 3. Pre-specified discriminating tests D1–D6 per site and pooled, with the decision-table row matched (Section 3.3). D2 attenuation is the proportional reduction of the HH coefficient after adjustment for SMAP soil moisture, antecedent precipitation, rice share and the HV × rice interaction; it is a consistency test at site-date resolution, not a mediation analysis. D3 contrasts are bounded-consistency only (left-censored flooding window). D6 shares are fitted water-cloud model term shares at peak season and are weakly identified (Section 5.4).

| Scope | D1 ratio trajectories (RVI rho by stratum) | D2 moisture attenuation | D3 flooding window | D4 band comparison | D5 non-crop controls | D6 WCM term shares | Decision-table row matched |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | rice-dominant -0.751 [-0.780, -0.717] (n=682); mixed -0.727 [-0.760, -0.690] (n=543); low-rice -0.568 [-0.649, -0.474] (n=232) | HH attenuation 0.543 [0.483, 0.598] | HH excess in-window minus outside -1.59 dB (bounded consistency only; left-censored; 690 rice blocks) | Paired benchmark, primary geometry — see Table 4 | Controls pass (no failure). urban: n=121, RVI range 0.096 | HV peak-season soil share 0.62–0.80 across strata (soil-dominant) | Row 2 |
| S1 | rice-dominant -0.628 [-0.693, -0.552] (n=211); mixed -0.456 [-0.615, -0.261] (n=74); low-rice -0.363 [-0.626, -0.026] (n=33) | HH attenuation 0.670 [0.320, 0.844] | HH excess in-window minus outside -1.08 dB (bounded consistency only; left-censored; 211 rice blocks) | Paired benchmark, primary geometry — see Table 4 | Controls pass (no failure). water: n=1; urban: n=266, RVI range 0.091 | HV peak-season soil share 0.83–0.99 across strata (soil-dominant) | Row 2 |
| S2 | rice-dominant -0.373 [-0.465, -0.274] (n=108); mixed -0.240 [-0.301, -0.177] (n=439); low-rice -0.202 [-0.247, -0.156] (n=640) | HH attenuation -1.485 [-2.381, -0.977] | HH excess in-window minus outside -1.30 dB (bounded consistency only; left-censored; 108 rice blocks) | Paired benchmark, primary geometry — see Table 4 | Controls pass (no failure). water: n=8, RVI range 0.183; urban: n=102, RVI range 0.088 | HV peak-season soil share 0.76–0.85 across strata (soil-dominant) | No row |
| S3 | rice-dominant -0.807 [-0.878, -0.700] (n=23); mixed -0.747 [-0.795, -0.688] (n=155); low-rice -0.645 [-0.669, -0.619] (n=1,305) | HH attenuation 0.306 [0.269, 0.356] | HH excess in-window minus outside -0.84 dB (bounded consistency only; left-censored; 23 rice blocks) | Paired benchmark, primary geometry — see Table 4 | Controls pass (no failure). water: n=1, RVI range 0.105; urban: n=68, RVI range 0.068 | HV peak-season soil share 0.69–0.72 across strata (soil-dominant) | No row |
| S4 | rice-dominant +0.566 [0.456, 0.660] (n=56); mixed +0.679 [0.651, 0.706] (n=211); low-rice +0.683 [0.670, 0.695] (n=1,019) | HH attenuation 62.588 [-39.323, 58.090] (unstable: near-zero unadjusted beta) | HH excess in-window minus outside +0.53 dB (bounded consistency only; left-censored; 56 rice blocks) | Paired benchmark, primary geometry — see Table 4 | Controls pass (no failure). urban: n=195, RVI range 0.079 | HV peak-season soil share 0.65–0.75 across strata (soil-dominant) | No row |
| Pooled (5 sites) | rice-dominant -0.658 [-0.690, -0.624] (n=1,080); mixed -0.411 [-0.453, -0.367] (n=1,422); low-rice -0.133 [-0.166, -0.100] (n=3,229) | HH attenuation 0.028 [-0.014, 0.051] | HH excess in-window minus outside -1.27 dB (bounded consistency only; left-censored; 885 rice blocks) | Paired benchmark, primary geometry — see Table 4 | Controls pass (no failure). S0 urban: n=121, RVI range 0.096; S1 water: n=1; S1 urban: n=266, RVI range 0.091; S2 water: n=8, RVI range 0.183; S2 urban: n=102, RVI range 0.088; S3 water: n=1, RVI range 0.105; S3 urban: n=68, RVI range 0.068; S4 urban: n=195, RVI range 0.079 | HV peak-season soil share 0.60–0.74 across strata (soil-dominant) | No row |

### 4.5. Paired Sentinel-1 benchmark

On identical block-dates, NISAR HV shows no consistent advantage over Sentinel-1 VH for tracking NDVI (Fig. 5, Table 4). The confirmatory primary-geometry variant is estimable at only two sites — the ascending Sentinel-1 pass is nearly anti-phased with the NISAR cadence at S0, S1 and S4, leaving fewer than four shared optical dates — and there it disagrees with itself: +0.23 [0.17, 0.30] in NISAR's favour at S2 (518 blocks) against −0.03 [−0.11, 0.05] at S3 (888 blocks), pooling to +0.07 [0.02, 0.12] over 1,406 blocks. The all-dates sensitivity covers four sites and pools to −0.03 [−0.05, −0.01] over 2,738 blocks (S0 +0.01 [−0.02, 0.05]; S2 +0.23; S3 +0.04 [0.00, 0.08]; S4 −0.38 [−0.43, −0.34], where Sentinel-1 VH is clearly stronger at the low-rice site). S1 is not estimable under either variant. The two variants bracket zero, and the per-site differences are large in both directions: for this estimand, in this season and geometry configuration, there is no consistent NISAR cross-polarisation advantage over Sentinel-1. This is the pre-accepted reportable outcome of the benchmark design, stated with the same bounds as an advantage would have been.

![Fig. 5. Paired Sentinel-1 benchmark: per...](figures/fig5_paired_benchmark.png)

Fig. 5. Paired Sentinel-1 benchmark: per-block paired Fisher-z difference in Spearman ρ (NISAR HV minus Sentinel-1 VH, each against NDVI) computed on identical block-dates, with 95% bootstrap confidence intervals (2 km super-block bootstrap, 1,000 replicates per site and 2,000 for the pooled intervals). Positive values favour NISAR. (a) Confirmatory variant restricted to each site's primary Sentinel-1 geometry (relative orbit 58 ascending; orbit 131 at S3): estimable only at S2 and S3, because the ascending Sentinel-1 pass is nearly anti-phased with the NISAR cadence at the other sites; pooled difference +0.067 [0.015, 0.122] over 1,406 paired blocks. (b) All-processed-dates sensitivity: pooled difference −0.031 [−0.054, −0.006] over 2,738 paired blocks. S1 is not estimable in either variant (only 2 of 10 optical dates shared). The two variants bracket zero: there is no consistent NISAR cross-polarisation advantage over Sentinel-1 for this estimand.

Table 4. Paired NISAR–Sentinel-1 benchmark on identical block-dates. The paired Fisher-z difference is the mean per-block difference between Fisher-z(ρ) for NISAR HV–NDVI and Sentinel-1 VH–NDVI (positive favours NISAR), with 2 km super-block bootstrap 95% confidence intervals (1,000 replicates per site; 2,000 for the pooled intervals). “Not estimable” means the frozen pairing rule left fewer than ten paired blocks with at least four shared matched dates each. “Paired block-date rows” counts the rows of the paired frame after merging the NISAR and Sentinel-1 panels on block and matched optical date: a Sentinel-1 series contributes one row per acquisition matched to that optical date, so the count can exceed the number of NISAR block-dates.

| Variant | Site | Status | Paired blocks | Paired block-date rows | NISAR HV median rho | Sentinel-1 VH median rho | Paired Fisher-z difference | Bootstrap 95% CI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Primary geometry | S0 | not estimable |  |  |  |  |  |  |
| Primary geometry | S1 | not estimable |  |  |  |  |  |  |
| Primary geometry | S2 | paired | 518 | 10692 | 0.517 | 0.300 | +0.232 | [0.168, 0.299] |
| Primary geometry | S3 | paired | 888 | 7440 | 0.600 | 0.700 | -0.029 | [-0.106, 0.045] |
| Primary geometry | S4 | not estimable |  |  |  |  |  |  |
| Primary geometry | Pooled | paired | 1406 |  |  |  | +0.067 | [0.015, 0.122] |
| All dates (sensitivity) | S0 | paired | 849 | 10276 | 0.464 | 0.429 | +0.014 | [-0.022, 0.051] |
| All dates (sensitivity) | S1 | not estimable |  |  |  |  |  |  |
| All dates (sensitivity) | S2 | paired | 518 | 10692 | 0.517 | 0.300 | +0.232 | [0.168, 0.299] |
| All dates (sensitivity) | S3 | paired | 722 | 14880 | 0.636 | 0.624 | +0.042 | [0.000, 0.079] |
| All dates (sensitivity) | S4 | paired | 649 | 4671 | 0.500 | 0.700 | -0.382 | [-0.425, -0.339] |
| All dates (sensitivity) | Pooled | paired | 2738 |  |  |  | -0.031 | [-0.054, -0.006] |

### 4.6. Machine-learning added-value benchmark

The predictive benchmark returns the designed null for NISAR's added value, and a clear positive for the confounders (Fig. 6, Table 5). For the NDVI-anomaly target under leave-one-site-out cross-validation, adding NISAR features to the Sentinel-1 baseline (C − A) changes R² by −0.017 (ridge; ΔRMSE +0.0011) and by +0.060 (histogram gradient boosting; ΔRMSE −0.0041, with the tree model ahead in three of five held-out sites) — small, model-dependent, and not consistent enough to support an added-value claim. NISAR alone (B) is worse than Sentinel-1 alone (A) out of site for both models (R² 0.08 vs 0.21 ridge; 0.19 vs 0.30 HGB). Adding the confounders (D − C) is the largest single improvement in the ladder (ΔR² +0.167 ridge, +0.150 HGB), and grouped permutation importance of the full tree model ranks the groups in the same order: confounders 0.030, Sentinel-1 0.021, NISAR 0.008. For the first-difference target, every ablation of both models is near null (R² between −0.01 and 0.08), i.e. neither radar predicts acquisition-to-acquisition NDVI changes out of site in this system. Under the secondary spatially blocked scheme (Supplementary Table S14), the confounder gain is similar (ΔR² +0.17 to +0.27) and the NISAR increment is larger (up to +0.15 for HGB) — the expected direction, since spatial folds test interpolation within known sites rather than transfer to an unseen site, which is why leave-one-site-out is primary. NISAR's contribution here is therefore mechanistic rather than predictive: it constrains why backscatter evolves over the season (Sections 4.3–4.4), even where it does not improve on the operational C-band benchmark at forecasting NDVI anomalies.

![Fig. 6. Machine-learning benchmark (leav...](figures/fig6_ml_benchmark.png)

Fig. 6. Machine-learning benchmark (leave-one-site-out cross-validation, five folds; 139,662 common-support block-dates). Feature sets: A = Sentinel-1 only, B = NISAR only, C = Sentinel-1 + NISAR, D = C + confounders (SMAP soil moisture, ERA5 precipitation and temperature, 2023 rice share, day of year). (a, b) Paired fold-mean changes in R² and RMSE for the NDVI-anomaly target when NISAR features are added to Sentinel-1 (C − A) and when confounders are added (D − C), for ridge regression and histogram gradient boosting (HGB). Adding NISAR changes R² by −0.017 (ridge) and +0.060 (HGB); adding confounders changes R² by +0.167 (ridge) and +0.150 (HGB). (c) Grouped permutation importance (ΔRMSE, mean ± s.d. across folds) of the full model (D, HGB): confounders 0.030, Sentinel-1 0.021, NISAR 0.008. (d) The first-difference target is near-null for both models (all R² ≈ 0–0.08).

Table 5. Machine-learning added-value benchmark under leave-one-site-out cross-validation (five folds; 139,662 common-support block-dates). Feature sets: A, Sentinel-1 only; B, NISAR only; C, Sentinel-1 + NISAR; D, C + confounders (SMAP soil moisture, ERA5 precipitation and temperature, 2023 rice share, day of year). Values are fold means; deltas are paired per-fold differences.

| Task (LOSO) | Model | Ablation | RMSE (mean over 5 folds) | R2 (mean over 5 folds) | Delta R2 vs A | Delta RMSE vs A |
| --- | --- | --- | --- | --- | --- | --- |
| NDVI anomaly | Ridge | A: Sentinel-1 only | 0.0999 | 0.214 |  |  |
| NDVI anomaly | Ridge | B: NISAR only | 0.1086 | 0.076 |  |  |
| NDVI anomaly | Ridge | C: Sentinel-1 + NISAR | 0.1010 | 0.197 |  |  |
| NDVI anomaly | Ridge | D: C + confounders | 0.0894 | 0.364 |  |  |
| NDVI anomaly | Ridge | Delta C − A (adding NISAR) |  |  | -0.017 | +0.0011 |
| NDVI anomaly | Ridge | Delta D − C (adding confounders) |  |  | +0.167 | -0.0116 |
| NDVI anomaly | HGB | A: Sentinel-1 only | 0.0941 | 0.303 |  |  |
| NDVI anomaly | HGB | B: NISAR only | 0.1015 | 0.192 |  |  |
| NDVI anomaly | HGB | C: Sentinel-1 + NISAR | 0.0900 | 0.363 |  |  |
| NDVI anomaly | HGB | D: C + confounders | 0.0783 | 0.513 |  |  |
| NDVI anomaly | HGB | Delta C − A (adding NISAR) |  |  | +0.060 | -0.0041 |
| NDVI anomaly | HGB | Delta D − C (adding confounders) |  |  | +0.150 | -0.0117 |
| First differences | Ridge | A: Sentinel-1 only | 0.0627 | 0.025 |  |  |
| First differences | Ridge | B: NISAR only | 0.0631 | 0.014 |  |  |
| First differences | Ridge | C: Sentinel-1 + NISAR | 0.0621 | 0.047 |  |  |
| First differences | Ridge | D: C + confounders | 0.0607 | 0.083 |  |  |
| First differences | Ridge | Delta C − A (adding NISAR) |  |  | +0.022 | -0.0006 |
| First differences | Ridge | Delta D − C (adding confounders) |  |  | +0.036 | -0.0014 |
| First differences | HGB | A: Sentinel-1 only | 0.0632 | -0.004 |  |  |
| First differences | HGB | B: NISAR only | 0.0638 | -0.007 |  |  |
| First differences | HGB | C: Sentinel-1 + NISAR | 0.0634 | -0.001 |  |  |
| First differences | HGB | D: C + confounders | 0.0619 | 0.041 |  |  |
| First differences | HGB | Delta C − A (adding NISAR) |  |  | +0.003 | +0.0001 |
| First differences | HGB | Delta D − C (adding confounders) |  |  | +0.042 | -0.0015 |

### 4.7. Product maturity check

No Validated GCOV granule exists for S0 track 129_A on 21 October 2026, and no Validated granule shares a track and acquisition date with any processed Provisional granule over the study window: the ten Validated granules over S0 in October–November 2026 begin on 24 October, after the final Provisional acquisition. A like-for-like Provisional-versus-Validated comparison is therefore not possible for summer 2026, and product-maturity effects cannot be bounded empirically in this study; the seasonal analysis uses Provisional GCOV throughout, and this is carried as a stated limitation (Section 5.4).

## 5. Discussion

### 5.1. Interpretation

Three findings organise the discussion. First, the agreement is real. NISAR HH and HV track NDVI within blocks at every site, the association survives removal of the shared seasonal cycle (double-anomaly), and it reappears in first differences; this is not the phenology tautology that a regional two-curve correlation would be, and it echoes, at satellite scale, the scatterometer result that L-band backscatter follows the seasonal course of the canopy [11]. Second, the channel that carries the agreement depends on the cropping system. In the rice belt, HH — the channel most sensitive to surface and double-bounce returns — leads, and the cross-polarised share of power falls as greenness peaks; at the low-rice Menoufia site the ordering inverts, HV leads, and RVI rises with NDVI exactly as a volume-scattering account predicts. The RVI anomaly is thus not a sensor malfunction or a processing artefact (the D5 controls are clean and the aggregation order does not matter); it is the signature of a mosaic in which a flooded crop's water-related returns outgrow its volume returns mid-season. Third, the mechanism evidence is genuinely two-sided, and the frozen decision table keeps us honest about it: the moisture-attenuation criterion is met at the two highest-rice sites but fails pooled, largely because the coastal S2 site reverses it, and the flooding-window test finds no positive HH excess where a simple double-bounce lead would put one. The defensible synthesis is narrower than either headline: in flooded-rice settings the seasonal L-band signal is substantially consistent with soil-moisture/irrigation-driven surface and double-bounce contributions superimposed on a canopy signal — the Row-2 reading at S0 and S1 — while the quantity that generalises across the Delta is the dependence of the RVI anomaly on rice share, not a single Delta-wide attenuation number.

S3 is the site that most resists this synthesis, and it is instructive. Its window-mean rice share is the study's lowest, yet its RVI anomaly is among the strongest, including within its low-rice stratum. Rice share at block level is therefore a strong organiser but not a complete explanation: S3's old-clay to reclaimed-sand gradient changes surface roughness and moisture dynamics at equal NDVI, and a surface-sensitive HH-led signal on the sandy fringe would produce the same qualitative pattern. Our layers describe that contrast only geographically, so we record the S3 exception as a target for a soil-texture-resolved follow-up rather than absorbing it into the rice story.

### 5.2. Relation to previous work

The HH-led rice response is physically precedented: it is the satellite-scale counterpart of the wave–vegetation–water interaction described for ERS-1 and RADARSAT rice monitoring [9,10], of the mechanism switching documented with dual-pol PALSAR over paddy [12], and of L-band inundation sensitivity under canopy [13,14]. What this study adds is the demonstration, with the operational NISAR product, at panel scale, and with the sign reversal at a low-rice contrast site observed in the same design. The RVI result extends rather than contradicts the index literature: dual-pol RVI was already the weakest performer among C-band dual-pol indices against canopy variables [15], and C-band ratios are known to mix moisture and structure [16,17]; a negative RVI–NDVI relation over a flooded-rice mosaic is what those precedents predict once a co-pol water-related term grows faster than the cross-pol volume term. Two apparent tensions with the proxy literature dissolve on inspection of the estimand. Anconitano et al. [6] found L-band HV at 100 m, not HH, to meet the NISAR cropland-area requirement — a classification estimand about crop presence, where depolarised volume return separates cropland from non-cropland; our HH-led result concerns seasonal greenness agreement within cropland, where the water term lives in HH. Likewise the UAVSAR finding that volume terms are the most reliable crop signals in United States cropland [5] is a rain-fed/irrigated-temperate result; our low-rice site reproduces it, and the flooded-rice sites bound its regime. Finally, the early NISAR soil-moisture evaluation's central lesson — pooled agreement can be near zero while within-site temporal agreement is positive [3] — is mirrored here in reverse: our pooled RVI estimate is small and imprecise (−0.34 [−0.82, 0.42]) precisely because the site-level values are strongly signed in opposite directions, which is why the panel decomposition, not the pooled number, carries the result.

### 5.3. Implications for NISAR agricultural monitoring

For monitoring practice in irrigated deltas, the implications are concrete. (i) NISAR HH and HV seasonal trajectories are usable greenness-tracking signals in this system — including under the cloud conditions that ration optical data — and within-block anomaly agreement, not raw levels, is the form in which they should be consumed. (ii) Ratio indices of the RVI family should not be transferred into flooded-rice mosaics as vegetation measures: over rice they can move against greenness for well-understood physical reasons, and any NISAR cropland or vegetation product that ingests them needs a flooding-aware interpretation in such systems [2, 6]. (iii) For the specific task of predicting NDVI dynamics out of site, the operational Sentinel-1 remains competitive: NISAR's added value in this study is mechanistic — L-band's sensitivity to the water side of the system (surface moisture, flooding, double-bounce) that C-band samples differently — rather than incremental predictive skill over C-band for greenness itself. That is a useful, bounded statement for the operational rice monitoring context in Egypt [21]: the new sensor's contribution is a different physical observable, not a better NDVI.

### 5.4. Limitations

- Product maturity. The analysis uses Provisional GCOV; no Validated granule shares track and date with any processed Provisional granule (Section 4.7), so product-maturity effects — material in principle, because the HH−HV seasonal differential behind the RVI anomaly is only ≈1.1 dB — cannot be bounded empirically for this season.
- One season, left-censored. A single summer season is analysed; rice planting and flooding (from 15 May) precede the first acquisition (23 June), so early flooding dynamics are unobserved and D3 is a bounded consistency test. Winter replication — a season with no flooded crop — is the natural control and remains future work.
- No field measurements. Reference data are triangulated published products (Section 2.5), not 2026 ground truth; the 2023 rice map predates the season by three years and fields rotate, so rice strata are priors; the Cyran calendar is transferred across governorates and years with ±15-day tolerance; nothing in the study validates crop condition, biomass, yield or product accuracy.
- Confounder resolution. SMAP soil moisture is a 9 km site-date covariate summarised from few pixel centres per window; irrigation — the dominant water input — is not observed at block level; D2 attenuation is therefore a consistency test, not evidence of mediation, and soil moisture may itself be a mediator or a fellow radar outcome.
- Block scale. Confirmatory estimands are stated at the 500 m block scale. In a post-freeze sensitivity (Supplementary Table S19), aggregating the panel to 1 km and 2 km blocks — block medians approximated by medians of constituent 500 m block medians — changes no association's sign and leaves magnitudes stable to slightly larger at four of five sites (S2 slightly weaker; the RVI magnitude grows at every site), so the 500 m conclusions are not an artefact of that aggregation choice; exact 250 m block medians are not computable from the retained products, which store 500 m block medians only.
- Site and panel caveats. S1's common mask covers 22.6% of its window and its panel (318 blocks) is the smallest; five purposively chosen windows are not a probability sample of the Delta, and pooled estimates average over these sites. Per-block correlations rest on 9–10 dates and are individually noisy; inference leans on the panel structure and ESS reporting.
- Dual-pol scope. HH/HV intensities support ratio and model-based analyses only; no polarimetric decomposition (Freeman–Durden, Cloude–Pottier) is possible or claimed, and the D6 water-cloud fits are weakly identified (NDVI proxies vegetation water content; several fits reach parameter bounds), so D6 is consistency evidence only. NDVI itself saturates in dense canopies and is soil-background sensitive early in the season.

## 6. Conclusions

Across five Nile Delta sites in the first full summer season of NISAR operations, L-band HH and HV backscatter agreed with optical greenness within 500 m blocks (pooled ρ = 0.71 and 0.63), and the agreement survived removal of the shared seasonal cycle. The dual-pol radar vegetation index did not behave as a vegetation index in the rice belt: its association with NDVI ran from −0.66 in rice-dominant blocks to −0.13 in low-rice blocks and reversed to +0.68 at the low-rice Menoufia site, where HV was the strongest channel — the textbook volume-scattering pattern. A pre-specified decision table supports a substantially soil-moisture/irrigation-driven reading of the seasonal signal at the two highest-rice sites, but matches no row pooled, so the mechanism conclusion is the rice-gradient dependence itself, stated with site bounds. NISAR HV showed no consistent paired advantage over Sentinel-1 VH on identical block-dates, and NISAR features added no consistent out-of-site predictive value for NDVI anomalies beyond Sentinel-1; the confounders carried the largest predictive gain. NISAR's early agricultural value in irrigated deltas is thus a distinct physical observable — sensitive to the water dynamics that structure these systems — rather than a superior greenness sensor, and its ratio indices require flooding-aware interpretation wherever paddy rice dominates the mosaic.

## Acknowledgements

This study uses NISAR data provided by NASA and ISRO through the Alaska Satellite Facility DAAC, Sentinel-1 and Sentinel-2 data from the Copernicus programme, SMAP data from the NASA National Snow and Ice Data Center, and ERA5 data from the Copernicus Climate Change Service. The project originated as Team Shiblanga's entry in the NASA Space Apps Challenge.

## Data availability

All analysis code, the frozen analysis plan (v2.0) with its amendment log, the derived per-block tables, the results files behind every number in this article, and the figure and table generation scripts are available in the project's public repository: https://github.com/MohamedO6/undula-nisar-nile-delta. NISAR GCOV products are available from NASA Earthdata (ASF DAAC); Sentinel-1 RTC and Sentinel-2 products from the Microsoft Planetary Computer; SMAP SPL3SMP_E from the NSIDC DAAC; the Africa Rice Map 2023 from Zenodo (https://doi.org/10.5281/zenodo.13729353); and ESA WorldCover 2021 from the WorldCover portal.

## References

[1]  P.A. Rosen, G.W. Bawden, P. Barela, et al., The NASA-ISRO SAR mission: a summary, IEEE Geosci. Remote Sens. Mag. 13 (2) (2025) 8–34. https://doi.org/10.1109/MGRS.2025.3578258

[2]  B. Chapman, et al., The NASA-ISRO SAR (NISAR) mission — validation of science measurement requirements, in: Proc. IEEE Int. Geosci. Remote Sens. Symp. (IGARSS) 2024, pp. 6623–6627. https://doi.org/10.1109/IGARSS53475.2024.10640858

[3]  C. Shi, C. Zhou, C. Liu, et al., Preliminary overpass level assessment of early NISAR 200 m L-band soil moisture: effects of quality control and sensor depth, Remote Sens. 18 (21) (2026) 3777. https://doi.org/10.3390/rs18213777

[4]  P. Lal, G. Singh, N.N. Das, R.B. Lohman, Validation of the NISAR multi-scale soil moisture retrieval algorithm across various spatial resolutions and landcovers using the ALOS-2 SAR data, J. Remote Sens. 5 (2025). https://doi.org/10.34133/remotesensing.0729

[5]  X. Huang, M. Reba, A. Coffin, B.R.K. Runkle, Y. Huang, B. Chapman, et al., Cropland mapping with L-band UAVSAR and development of NISAR products, Remote Sens. Environ. 253 (2021) 112180. https://doi.org/10.1016/j.rse.2020.112180

[6]  G. Anconitano, S.-B. Kim, B. Chapman, J. Martinez, P. Siqueira, N. Pierdicca, Classification of crop area using PALSAR, Sentinel-1, and Planet data for the NISAR mission, Remote Sens. 16 (11) (2024) 1975. https://doi.org/10.3390/rs16111975

[7]  S. Kraatz, S. Rose, M.H. Cosh, N. Torbick, X. Huang, P. Siqueira, Performance evaluation of UAVSAR and simulated NISAR data for crop/noncrop classification over Stoneville, MS, Earth Space Sci. 8 (1) (2021). https://doi.org/10.1029/2020EA001363

[8]  A. Nihar, A. Verma, D. Mandal, F. Dell'Acqua, A. Bhattacharya, Crop classification using dual-pol scattering powers from simulated NISAR L-band SAR data, IEEE J. Sel. Top. Appl. Earth Obs. Remote Sens. 19 (2026) 9998–10012. https://doi.org/10.1109/JSTARS.2026.3672479

[9]  T. Le Toan, F. Ribbes, L.-F. Wang, N. Floury, K.-H. Ding, J.A. Kong, M. Fujita, T. Kurosu, Rice crop mapping and monitoring using ERS-1 data based on experiment and modeling results, IEEE Trans. Geosci. Remote Sens. 35 (1) (1997) 41–56. https://doi.org/10.1109/36.551933

[10]  F. Ribbes, T. Le Toan, Rice field mapping and monitoring with RADARSAT data, Int. J. Remote Sens. 20 (4) (1999) 745–765. https://doi.org/10.1080/014311699213172

[11]  Y. Inoue, T. Kurosu, H. Maeno, S. Uratsuka, T. Kozu, K. Dabrowska-Zielinska, J. Qi, Season-long daily measurements of multifrequency (Ka, Ku, X, C, and L) and full-polarization backscatter signatures over paddy rice field and their relationship with biological variables, Remote Sens. Environ. 81 (2–3) (2002) 194–204. https://doi.org/10.1016/S0034-4257(01)00343-1

[12]  K. Nakamura, T. Moriyama, Feasibility study of paddy rice monitoring using dual polarization PALSAR data, J. Remote Sens. Soc. Japan 37 (2) (2017) 93–104. https://doi.org/10.11440/rssj.37.93

[13]  X. Huang, et al., Rice inundation assessment using polarimetric UAVSAR data, Earth Space Sci. 8 (3) (2021). https://doi.org/10.1029/2020EA001554

[14]  G. Segami, K. Oyoshi, S. Sobue, W. Takeuchi, Characterizing L-band backscatter in inundated and non-inundated rice paddies for water management monitoring, Remote Sens. 18 (2) (2026) 370. https://doi.org/10.3390/rs18020370

[15]  D. Mandal, V. Kumar, D. Ratha, S. Dey, A. Bhattacharya, J.M. Lopez-Sanchez, H. McNairn, Y.S. Rao, Dual polarimetric radar vegetation index for crop growth monitoring using Sentinel-1 SAR data, Remote Sens. Environ. 247 (2020) 111954. https://doi.org/10.1016/j.rse.2020.111954

[16]  A. Veloso, S. Mermoz, A. Bouvet, T. Le Toan, M. Planells, J.-F. Dejoux, E. Ceschia, Understanding the temporal behavior of crops using Sentinel-1 and Sentinel-2-like data for agricultural applications, Remote Sens. Environ. 199 (2017) 415–426. https://doi.org/10.1016/j.rse.2017.07.015

[17]  S. Khabbazan, P. Vermunt, S. Steele-Dunne, et al., Crop monitoring using Sentinel-1 data: a case study from the Netherlands, Remote Sens. 11 (16) (2019) 1887. https://doi.org/10.3390/rs11161887

[18]  M. Maze, S. Attaher, M.O. Taqi, et al., Enhanced agricultural land use/land cover classification in the Nile Delta using Sentinel-1 and Sentinel-2 data and machine learning, ISPRS J. Photogramm. Remote Sens. 229 (2025) 239–253. https://doi.org/10.1016/j.isprsjprs.2025.08.019

[19]  A.M. Ali, I. Savin, A. Poddubskiy, M. Abouelghar, N. Saleh, K. Abutaleb, M. El-Shirbeny, P. Dokukin, Integrated method for rice cultivation monitoring using Sentinel-2 data and leaf area index, Egypt. J. Remote Sens. Space Sci. 24 (3) (2021) 431–441. https://doi.org/10.1016/j.ejrs.2020.06.007

[20]  K. Cyran, et al., Retrieving crop phenology at field-scale in the Nile Delta based on Sen2Like and PlanetScope data, Int. J. Appl. Earth Obs. Geoinf. 142 (2025) 104716. https://doi.org/10.1016/j.jag.2025.104716

[21]  R. Mathieu (IRRI), Tanta University, ESA, Mapping of rice areas in Egypt using SAR imagery, RIICE technical report, Zenodo (2022). https://doi.org/10.5281/zenodo.7539805

[22]  S. Shi, Y. Ye, R. Xiao, Evaluation of food security based on remote sensing data — taking Egypt as an example, Remote Sens. 14 (12) (2022) 2876. https://doi.org/10.3390/rs14122876

[23]  A. Alkhawaga, M. Mohamed, B. Zeidan, et al., Assessment of land use/land cover changes for Kafr El-Sheikh governorate, Egypt, utilizing remote sensing, Sci. Rep. 15 (2025) 12600. https://doi.org/10.1038/s41598-025-96601-7

[24]  J. Jiang, et al., The 20 m Africa rice distribution map of 2023, Earth Syst. Sci. Data 17 (2025) 1781–1805. https://doi.org/10.5194/essd-17-1781-2025. Dataset: https://doi.org/10.5281/zenodo.13729353

[25]  R. DerSimonian, N. Laird, Meta-analysis in clinical trials, Control. Clin. Trials 7 (3) (1986) 177–188. https://doi.org/10.1016/0197-2456(86)90046-2

[26]  E.P.W. Attema, F.T. Ulaby, Vegetation modeled as a water cloud, Radio Sci. 13 (2) (1978) 357–364. https://doi.org/10.1029/RS013i002p00357
