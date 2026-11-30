# Provenance — crop_shares_rice2023.csv

- **Source product:** *The 20 m Africa rice distribution map of 2023* —
  Jiang, J., et al. (2025), Earth Syst. Sci. Data 17, 1781–1805.
  DOI (paper): 10.5194/essd-17-1781-2025. DOI (dataset):
  10.5281/zenodo.13729353. Licence: CC BY 4.0.
- **Files used:** `Egypt-0000000000-0000000000.tif` (covers all sites
  S0–S4; MD5 f4d32147207b853cdab2ec9f8a6fedc0, verified against the
  Zenodo record 2026-11-30) and `Egypt-0000000000-0000065536.tif`
  (lon > 35.05 E only; not used for any site). Stored under
  `data/raw/rice2023/` (git-ignored, re-downloadable).
- **Content:** binary rice / non-rice classification at 20 m
  (0.0001797°), EPSG:4326, reference year **2023**.
- **Stated accuracy (from the paper, via docs/GROUND_DATA_AUDIT.md §4b):**
  average classification accuracy > 85 %, R² > 0.9 against national
  statistics; Egypt paddy area in the product 689,114 ha (2023).
- **Processing (src/02b_crop_layers.py, step 02b):** tile reprojected with
  averaging onto each site's EPSG:32636 50 m grid (400 × 400), giving a
  per-cell rice fraction; per-block share = mean over the block's
  10 × 10 cells (500 m blocks, common.block_ids_grid() order, 1600
  blocks/site). `rice_share_2023` ∈ [0, 1].
- **Site means (fraction of window area):** S0 0.443 · S1 0.333 ·
  S2 0.184 · S3 0.068 · S4 0.089. Blocks ≥ 50 % rice: S0 690, S1 473,
  S2 117, S3 23, S4 56 (of 1600).
- **Caveats (binding for the manuscript):** (1) 2023 vintage vs the 2026
  analysis season — a stratification *prior*, not a 2026 measurement;
  individual fields rotate even though northern-Delta rice extent is
  administratively constrained (MWRI allotments). (2) S4 (Menoufia,
  designated no-rice control) is **not** zero in this mask (mean 0.089;
  56 blocks ≥ 50 %): per SITES_AND_DESIGN §2/S4 rule, treat S4 as
  **low-rice** and analyse the rice contrast as a gradient unless a
  better layer (WaPOR / own classification) shows these are mask false
  positives. (3) S2's lower share partly reflects open water/coast in
  the window (share is of total window area, not of cropland area).
