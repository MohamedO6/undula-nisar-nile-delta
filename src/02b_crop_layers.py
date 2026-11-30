"""Step 02b (part 1) — crop-composition reference layers -> per-block shares.

Implements the crop-composition arm of design §4.5.3 (SITES_AND_DESIGN.md)
from the sources ranked "acquire now" in docs/GROUND_DATA_AUDIT.md:

1. Africa Rice Map 2023 (Jiang et al. 2025, ESSD 17:1781-1805; Zenodo
   10.5281/zenodo.13729353, CC BY 4.0) — binary 20 m rice mask for Egypt.
   Per-block rice share for S0-S4 -> data/derived/crop_shares_rice2023.csv.
   Vintage caveat: the mask is 2023, the analysis season is 2026; rice
   extent in the northern Delta is administratively constrained (MWRI
   allotments), so it is used as a stratification prior, not as a 2026
   measurement (audit §4b).
2. Cyran et al. 2025 (JAG 142:104716) Table 3 reference crop calendar for
   El Gharbia -> data/derived/phenology_calendar_cyran2025.csv, the timing
   anchor for the D3 flooding-window test.
3. FAO WaPOR Phase 2 Egypt crop-type maps 2023-24 (Sidi Ghazi et al.) —
   BLOCKED at acquisition time: the FAO Agro-informatics dataset page
   exposes only an interactive share view on data.apps.fao.org
   (share=f-52f1a421-df41-404a-b519-c0b7c4128ef4); no direct file/API
   download route was found (see data/raw/wapor/README.md). When the
   raster is obtained it drops in as data/raw/wapor/*.tif and
   build_wapor_shares() produces crop_shares_wapor_s0.csv with the S0
   overlap verification as its first step.

Loader contract for downstream steps (05 adjusted models):

    from importlib import import_module
    crop = import_module("02b_crop_layers")
    rice = crop.load_crop_shares("S0")            # DataFrame[block, rice_share_2023]
    cal  = crop.load_phenology_calendar()         # DataFrame[crop, plant_md, ...]

Shares are fractions in [0, 1] of the block's 50 m cells classified rice
(2023 mask reprojected with averaging onto the site grid, then averaged
over the block's 10x10 cells) — one row per block, all 1600 blocks, in
common.block_ids_grid() order.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (BLOCKS_PER_SIDE, GRID_N, CELL_M, EPSG, SITES,  # noqa: E402
                    aggregate_blocks, site_window_utm)

ROOT = Path(__file__).resolve().parents[1]
RICE_TILES = [ROOT / "data/raw/rice2023/Egypt-0000000000-0000000000.tif",
              ROOT / "data/raw/rice2023/Egypt-0000000000-0000065536.tif"]
RICE_OUT = ROOT / "data/derived/crop_shares_rice2023.csv"
PHENO_OUT = ROOT / "data/derived/phenology_calendar_cyran2025.csv"
WAPOR_DIR = ROOT / "data/raw/wapor"
WAPOR_OUT = ROOT / "data/derived/crop_shares_wapor_s0.csv"

RICE_SOURCE = ("Africa Rice Map 2023, Jiang et al. 2025 ESSD 17:1781-1805, "
               "Zenodo 10.5281/zenodo.13729353, CC BY 4.0")


# ------------------------------------------------------------------ IO
def read_local_on_grid(path: Path, site_id: str,
                       resampling: str = "average") -> np.ndarray:
    """Read a local raster window onto the site's 50 m grid (float32).

    Same contract as gridio.read_asset_on_grid but for local files (no
    Planetary Computer signing). Averaging resampling turns the binary
    rice mask into per-cell rice fractions.
    """
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject, transform_bounds
    from rasterio.windows import Window, from_bounds
    import math

    left, bottom, right, top = site_window_utm(site_id)
    with rasterio.open(path) as src:
        box = transform_bounds(EPSG, src.crs, left, bottom, right, top,
                               densify_pts=21)
        win = from_bounds(*box, src.transform)
        win = Window(math.floor(win.col_off), math.floor(win.row_off),
                     math.ceil(win.col_off + win.width) - math.floor(win.col_off),
                     math.ceil(win.row_off + win.height) - math.floor(win.row_off))
        data = src.read(1, window=win, boundless=True, fill_value=0)
        native_transform = src.window_transform(win)
        native_crs = src.crs
    target = np.zeros((GRID_N, GRID_N), dtype=np.float32)
    reproject(data.astype(np.float32), target,
              src_transform=native_transform, src_crs=native_crs,
              dst_transform=from_origin(left, top, CELL_M, CELL_M),
              dst_crs=EPSG,
              resampling=getattr(Resampling, resampling))
    return target


def _tile_for_site(site_id: str) -> Path:
    """First rice tile whose bounds contain the site window centre."""
    import rasterio
    from pyproj import Transformer
    s = SITES[site_id]
    for tile in RICE_TILES:
        if not tile.exists():
            continue
        with rasterio.open(tile) as src:
            b = src.bounds
            if src.crs.to_epsg() != 4326:
                lon, lat = Transformer.from_crs(
                    src.crs, 4326, always_xy=True).transform(s["lon"], s["lat"])
            else:
                lon, lat = s["lon"], s["lat"]
            if b.left <= lon <= b.right and b.bottom <= lat <= b.top:
                return tile
    raise FileNotFoundError(f"no rice tile covers {site_id}")


# ------------------------------------------------------------------ builds
def build_rice_shares(site_ids: list[str] | None = None) -> pd.DataFrame:
    """Per-block rice share (2023 mask) for each site -> RICE_OUT."""
    site_ids = site_ids or list(SITES)
    frames = []
    for site_id in site_ids:
        frac_grid = read_local_on_grid(_tile_for_site(site_id), site_id)
        share, _ = aggregate_blocks(frac_grid, np.ones_like(frac_grid, bool),
                                    statistic="mean")
        frames.append(pd.DataFrame({
            "site": site_id,
            "block": np.arange(BLOCKS_PER_SIDE ** 2, dtype=int),
            "rice_share_2023": np.clip(share, 0.0, 1.0),
        }))
        print(f"{site_id}: mean rice share "
              f"{frames[-1]['rice_share_2023'].mean():.3f}")
    out = pd.concat(frames, ignore_index=True)
    RICE_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(RICE_OUT, "w") as fh:
        fh.write(f"# source: {RICE_SOURCE}\n")
        fh.write("# rice_share_2023 = fraction of block area classified rice "
                 "in the 2023 mask (20 m, binary) averaged onto the 500 m "
                 "block grid; 2023 vintage used as stratification prior for "
                 "the 2026 season (see docs/GROUND_DATA_AUDIT.md §4b)\n")
        out.to_csv(fh, index=False)
    return out


# Cyran et al. 2025, Table 3 (reference calendar, El Gharbia; phenology
# metrics in that study were evaluated against it with a ±15-day tolerance).
CYRAN_CALENDAR = [
    # crop, season, plant (MM-DD), harvest (MM-DD)
    ("rice", "summer", "05-15", "10-10"),
    ("maize", "summer", "05-01", "08-10"),
    ("wheat", "winter", "11-10", "05-01"),
    ("clover", "winter", "10-01", "05-01"),
]
CYRAN_CITATION = ("Cyran, K., et al. (2025). Retrieving crop phenology at "
                  "field-scale in the Nile Delta based on Sen2Like and "
                  "PlanetScope data. Int. J. Appl. Earth Obs. Geoinf. 142, "
                  "104716. DOI: 10.1016/j.jag.2025.104716 — Table 3 "
                  "reference crop calendar (El Gharbia, ground data via "
                  "Tanta University); evaluation tolerance ±15 days.")


def build_phenology_calendar() -> pd.DataFrame:
    df = pd.DataFrame(CYRAN_CALENDAR,
                      columns=["crop", "season", "plant_md", "harvest_md"])
    df["tolerance_days"] = 15
    PHENO_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(PHENO_OUT, "w") as fh:
        fh.write(f"# {CYRAN_CITATION}\n")
        fh.write("# plant_md / harvest_md are month-day (MM-DD); apply to the "
                 "season year. Rice flooding/transplant precedes and overlaps "
                 "the 15-May planting anchor — D3 flooding window = "
                 "[plant - tolerance, plant + tolerance] unless the frozen "
                 "plan states otherwise.\n")
        df.to_csv(fh, index=False)
    return df


def build_wapor_shares() -> pd.DataFrame | None:
    """Per-block WaPOR crop-class shares for S0, IF the raster is present.

    First step is the audit's mandated verification: geometric overlap of
    the Sidi Ghazi map footprint with the S0 window (km² and % of S0).
    Returns None (and prints the blocker) when no raster has been
    obtained — see data/raw/wapor/README.md.
    """
    tiles = sorted(WAPOR_DIR.glob("*.tif"))
    if not tiles:
        print("WaPOR: no raster in data/raw/wapor/ — download blocked at "
              "the FAO data-apps share view; see data/raw/wapor/README.md. "
              "Skipping crop_shares_wapor_s0.csv.")
        return None
    import rasterio
    from rasterio.warp import transform_bounds
    left, bottom, right, top = site_window_utm("S0")
    s0_area_km2 = ((right - left) / 1000) ** 2
    frames = []
    for tile in tiles:
        with rasterio.open(tile) as src:
            b = transform_bounds(src.crs, EPSG, *src.bounds) \
                if str(src.crs) != f"EPSG:{EPSG}" else src.bounds
        ix = max(0.0, min(right, b[2]) - max(left, b[0]))
        iy = max(0.0, min(top, b[3]) - max(bottom, b[1]))
        inter_km2 = ix * iy / 1e6
        print(f"WaPOR {tile.name}: overlap with S0 = {inter_km2:.1f} km² "
              f"({100 * inter_km2 / s0_area_km2:.1f}% of the S0 window)")
        if inter_km2 == 0:
            continue
        grid = read_local_on_grid(tile, "S0", resampling="nearest")
        classes, counts = np.unique(grid[np.isfinite(grid)], return_counts=True)
        for cls in classes:
            share, _ = aggregate_blocks((grid == cls).astype(float),
                                        np.ones_like(grid, bool),
                                        statistic="mean")
            frames.append(pd.DataFrame({
                "site": "S0", "block": np.arange(BLOCKS_PER_SIDE ** 2),
                "wapor_class": cls, "share": np.clip(share, 0, 1)}))
    if frames:
        out = pd.concat(frames, ignore_index=True)
        out.to_csv(WAPOR_OUT, index=False)
        return out
    return None


# ------------------------------------------------------------------ loaders
def load_crop_shares(site_id: str, path: Path = RICE_OUT) -> pd.DataFrame:
    """Loader contract: per-block crop shares for one site (1600 rows)."""
    df = pd.read_csv(path, comment="#")
    return df[df["site"] == site_id].reset_index(drop=True)


def load_phenology_calendar(path: Path = PHENO_OUT) -> pd.DataFrame:
    return pd.read_csv(path, comment="#", dtype={"plant_md": str,
                                                 "harvest_md": str})


if __name__ == "__main__":
    build_rice_shares()
    build_phenology_calendar()
    build_wapor_shares()
