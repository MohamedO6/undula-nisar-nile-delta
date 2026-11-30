"""Shared definitions for the Undula NISAR paper v2 pipeline.

Single source of truth for sites, season, analysis grid and block geometry.
Design references: docs/SITES_AND_DESIGN.md (sites S0-S4, 500 m primary
blocks, 50 m analysis grid, common-support rule) and
docs/ANALYSIS_PLAN_V2.md (Provisional GCOV, summer 2026, tracks
129A / 028A / 007D, winter arm dropped 2026-11-30).
"""
from __future__ import annotations

import numpy as np

# ---------------------------------------------------------------- sites
# Centres from SITES_AND_DESIGN.md section 1.1 / 2. Windows are 20 x 20 km.
SITES = {
    "S0": {"name": "Kafr El Sheikh", "lat": 31.10, "lon": 30.95,
           "role": "v1 reference; rice + sugar beet + cotton"},
    "S1": {"name": "Mansoura-Belqas, Dakahlia", "lat": 31.08, "lon": 31.42,
           "role": "replication pair; rice-heavy old lands"},
    "S2": {"name": "Kafr Saad-Faraskur, Damietta", "lat": 31.28, "lon": 31.70,
           "role": "water/salinity end-member; masking stress test"},
    "S3": {"name": "Damanhur-Nubaria fringe, Beheira", "lat": 30.95, "lon": 30.42,
           "role": "soil contrast; old clay to reclaimed sand"},
    "S4": {"name": "Shibin El Kom-Quesna, Menoufia", "lat": 30.62, "lon": 30.95,
           "role": "no-rice (no paddy flooding) control"},
}
WINDOW_KM = 20.0
EPSG = 32636  # UTM 36N, as v1

# ---------------------------------------------------------------- season
# Summer 2026 only (amended plan). Catalogue window matches DATA_ACCESS.md.
SEASON_START = "2026-06-01"
SEASON_END = "2026-10-31"
MAX_DATE_GAP_DAYS = 4  # v1 matching rule, retained

# ---------------------------------------------------------------- grid/blocks
CELL_M = 50                       # analysis grid (v1)
GRID_N = int(WINDOW_KM * 1000 // CELL_M)   # 400 x 400 cells per site
BLOCK_M_PRIMARY = 500
BLOCK_PX = BLOCK_M_PRIMARY // CELL_M       # 10 cells per block side
BLOCKS_PER_SIDE = GRID_N // BLOCK_PX       # 40 x 40 = 1600 blocks per site
SUPERBLOCK_BLOCKS = 4             # 2 km super-blocks = 4 x 4 blocks (bootstrap)
MIN_BLOCK_VALID_FRACTION = 0.80   # block-date eligibility (design 3.1/3.2)
MIN_BLOCK_DATES_FRACTION = 0.80

NISAR_TRACKS = ["129_A", "028_A", "007_D"]  # amended plan v2


def site_bbox(site_id: str) -> tuple[float, float, float, float]:
    """Approximate lon/lat bbox of the site's 20 x 20 km window.

    Used for catalogue queries only (an upper-bound search box, as in
    DATA_ACCESS.md); exact UTM windows are built by site_window_utm().
    """
    s = SITES[site_id]
    half_lat = (WINDOW_KM / 2) / 111.0
    half_lon = (WINDOW_KM / 2) / (111.0 * np.cos(np.radians(s["lat"])))
    return (s["lon"] - half_lon, s["lat"] - half_lat,
            s["lon"] + half_lon, s["lat"] + half_lat)


def site_window_utm(site_id: str):
    """(left, bottom, right, top) in EPSG:32636, snapped to the 50 m grid."""
    from pyproj import Transformer
    s = SITES[site_id]
    cx, cy = Transformer.from_crs(4326, EPSG, always_xy=True).transform(
        s["lon"], s["lat"])
    half = WINDOW_KM * 500
    left = round((cx - half) / CELL_M) * CELL_M
    bottom = round((cy - half) / CELL_M) * CELL_M
    return (left, bottom, left + GRID_N * CELL_M, bottom + GRID_N * CELL_M)


def block_index(row_px: int, col_px: int) -> int:
    """Block id (0..1599) for a 50 m cell at (row_px, col_px) in the grid."""
    return (row_px // BLOCK_PX) * BLOCKS_PER_SIDE + (col_px // BLOCK_PX)


def block_ids_grid() -> np.ndarray:
    """(GRID_N, GRID_N) int array of block ids for every cell."""
    br = (np.arange(GRID_N) // BLOCK_PX)[:, None]
    bc = (np.arange(GRID_N) // BLOCK_PX)[None, :]
    return (br * BLOCKS_PER_SIDE + bc).astype(np.int32)


def aggregate_blocks(values: np.ndarray, valid: np.ndarray,
                     statistic: str = "median") -> tuple[np.ndarray, np.ndarray]:
    """Aggregate a (GRID_N, GRID_N) array to per-block statistics.

    Returns (block_stat, block_valid_fraction), each length
    BLOCKS_PER_SIDE**2, NaN where a block has no valid cells.
    Only valid cells contribute; this is the common-support workhorse:
    callers pass the *same* valid mask for radar and optical arrays.
    """
    values = np.asarray(values, dtype=np.float64)
    valid = np.asarray(valid, dtype=bool)
    nb = BLOCKS_PER_SIDE
    v = values.reshape(nb, BLOCK_PX, nb, BLOCK_PX)
    m = valid.reshape(nb, BLOCK_PX, nb, BLOCK_PX)
    frac = m.mean(axis=(1, 3)).ravel()
    out = np.full(nb * nb, np.nan)
    flat_v = v.transpose(0, 2, 1, 3).reshape(nb * nb, BLOCK_PX * BLOCK_PX)
    flat_m = m.transpose(0, 2, 1, 3).reshape(nb * nb, BLOCK_PX * BLOCK_PX)
    for i in range(nb * nb):
        cells = flat_v[i][flat_m[i]]
        cells = cells[np.isfinite(cells)]
        if cells.size:
            out[i] = np.median(cells) if statistic == "median" else cells.mean()
    return out, frac


def rvi_from_linear(hh_linear: np.ndarray, hv_linear: np.ndarray) -> np.ndarray:
    """Dual-pol RVI = 4*HV/(HH+HV) on linear gamma0 (v1 definition)."""
    hh = np.asarray(hh_linear, dtype=np.float64)
    hv = np.asarray(hv_linear, dtype=np.float64)
    denom = hh + hv
    out = np.full(np.broadcast(hh, hv).shape, np.nan)
    good = np.isfinite(hh) & np.isfinite(hv) & (denom > 0)
    np.divide(4.0 * hv, denom, out=out, where=good)
    return out


def to_db(x):
    with np.errstate(divide="ignore", invalid="ignore"):
        return 10.0 * np.log10(x)


def to_linear(db):
    return 10.0 ** (np.asarray(db, dtype=np.float64) / 10.0)
