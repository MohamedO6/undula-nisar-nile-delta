#!/usr/bin/env python3
"""Step 02 — Optical NDVI (Sentinel-2 primary, Landsat for v1 continuity).

Computes per-block (500 m primary) NDVI summaries on the common valid-pixel
mask for a site-season, following SITES_AND_DESIGN.md sections 3.1-3.2:
  * fixed 50 m grid, identical for radar and optical (common support);
  * common mask = pixels valid on >= MIN_BLOCK_DATES_FRACTION (80%) of
    processed dates (design 3.1, open item O-2; the 3-date pilot used the
    all-dates intersection, which coincides at pilot scale only if every
    date is valid — full runs use the 80% rule implemented in process());
  * block statistic = median of cell NDVI within the block on the mask.

Outputs:
  data/derived/per_block_optical_<site>.csv
  data/derived/common_mask_<site>_optical.npz   (consumed by 03 and 04 so
  every sensor is summarised on the identical mask)

Pilot:  python src/02_optical.py --site S0 --source sentinel2 --max-dates 3
Full:   python src/02_optical.py --site S0 --source sentinel2
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (MIN_BLOCK_DATES_FRACTION, SEASON_START, SEASON_END,  # noqa: E402
                    aggregate_blocks, site_bbox)
from gridio import read_asset_on_grid, search_mpc, pick_evenly  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DERIVED = ROOT / "data" / "derived"

# ------------------------------------------------------------ pure QA/NDVI
S2_SCL_REJECT = {0, 1, 3, 8, 9, 10, 11}  # nodata, saturated, shadow, cloud
# med/high, cirrus, snow (SCL classes)


def ndvi_sentinel2(red_dn, nir_dn, scl):
    """Sentinel-2 L2A: reflectance = DN/10000; SCL-masked NDVI + valid mask."""
    red = np.asarray(red_dn, dtype=np.float64) / 10000.0
    nir = np.asarray(nir_dn, dtype=np.float64) / 10000.0
    scl = np.asarray(scl)
    valid = (~np.isin(scl, list(S2_SCL_REJECT)) & (red > 0) & (nir > 0)
             & np.isfinite(red) & np.isfinite(nir) & ((nir + red) > 0))
    ndvi = np.full(red.shape, np.nan)
    np.divide(nir - red, nir + red, out=ndvi, where=valid)
    return ndvi, valid


# Landsat C2 L2 — ported from v1 season_check.py (frozen plan constants).
LS_SCALE, LS_OFFSET = 0.0000275, -0.2
LS_QA_PIXEL_REJECT_BITS = [0, 1, 2, 3, 4, 5]
LS_QA_RADSAT_REJECT_BITS = [3, 4, 11]
LS_AEROSOL_REJECT_LEVELS = [3]


def ndvi_landsat(red_dn, nir_dn, qa_pixel, qa_radsat, qa_aerosol):
    """USGS C2 scaling (offset BEFORE NDVI) + explicit bit masks (v1 rules)."""
    red_dn, nir_dn = np.asarray(red_dn), np.asarray(nir_dn)
    r = red_dn.astype(np.float64) * LS_SCALE + LS_OFFSET
    n = nir_dn.astype(np.float64) * LS_SCALE + LS_OFFSET
    qa_mask = sum(1 << b for b in LS_QA_PIXEL_REJECT_BITS)
    sat_mask = sum(1 << b for b in LS_QA_RADSAT_REJECT_BITS)
    valid = ((qa_pixel & qa_mask) == 0) & ((qa_radsat & sat_mask) == 0)
    valid &= (red_dn != 0) & (nir_dn != 0) & ((qa_aerosol & 1) == 0)
    valid &= ~np.isin((qa_aerosol >> 6) & 3, LS_AEROSOL_REJECT_LEVELS)
    valid &= np.isfinite(r) & np.isfinite(n) & (r >= 0) & (r <= 1) \
        & (n >= 0) & (n <= 1) & ((r + n) > 0)
    ndvi = np.full(r.shape, np.nan)
    np.divide(n - r, n + r, out=ndvi, where=valid)
    return ndvi, valid


# ------------------------------------------------------------ processing
def process(site: str, source: str, max_dates: int | None) -> pd.DataFrame:
    bbox = site_bbox(site)
    if source == "sentinel2":
        items = search_mpc("sentinel-2-l2a", bbox, SEASON_START, SEASON_END)
        items = [i for i in items
                 if (i["properties"].get("eo:cloud_cover") or 100) < 60]
        asset_names = ("B04", "B08", "SCL")
    else:
        items = search_mpc("landsat-c2-l2", bbox, SEASON_START, SEASON_END)
        items = [i for i in items if i["id"].endswith("_T1")]
        asset_names = ("red", "nir08", "qa_pixel", "qa_radsat", "qa_aerosol")
    if not items:
        raise RuntimeError(f"No {source} items for {site}")
    # Group by date: a 20 km window can span two tiles/paths (e.g.
    # T36RUV + T36RTV); items of one date are mosaicked first-valid-wins
    # per pixel, so a date always covers the whole window.
    by_date: dict[str, list] = {}
    for i in items:
        by_date.setdefault(i["properties"]["datetime"][:10], []).append(i)
    all_dates = sorted(by_date)
    if max_dates and len(all_dates) > max_dates:
        idx = np.linspace(0, len(all_dates) - 1, max_dates).round().astype(int)
        all_dates = [all_dates[i] for i in sorted(set(idx))]

    cubes, valids, dates = [], [], []
    for date in all_dates:
        ndvi_acc, valid_acc = None, None
        for item in by_date[date]:
            arrays = [read_asset_on_grid(item["assets"][a]["href"], site,
                                         resampling="nearest" if a in
                                         ("SCL", "qa_pixel", "qa_radsat",
                                          "qa_aerosol")
                                         else "average")
                      for a in asset_names]
            if source == "sentinel2":
                ndvi, valid = ndvi_sentinel2(*arrays)
            else:
                ndvi, valid = ndvi_landsat(*[a.astype(np.int64) for a in arrays])
            if ndvi_acc is None:
                ndvi_acc, valid_acc = ndvi, valid
            else:
                fill = valid & ~valid_acc
                ndvi_acc = np.where(fill, ndvi, ndvi_acc)
                valid_acc = valid_acc | valid
        cubes.append(ndvi_acc.astype(np.float32))
        valids.append(valid_acc)
        dates.append(date)
        print(f"{site} {source} {date} ({len(by_date[date])} items): "
              f"{valid_acc.mean():.1%} valid cells", flush=True)

    cube = np.stack(cubes)
    # O-2 / design 3.1: common support = cells valid (and finite) on at
    # least MIN_BLOCK_DATES_FRACTION of the processed dates, NOT the
    # all-dates intersection (which collapses over a full season).
    valid_stack = np.stack(valids) & np.isfinite(cube)
    date_valid_fraction = valid_stack.mean(axis=0)
    common = date_valid_fraction >= MIN_BLOCK_DATES_FRACTION
    print(f"common mask (>= {MIN_BLOCK_DATES_FRACTION:.0%} of "
          f"{len(dates)} dates): {common.mean():.1%} of window", flush=True)
    DERIVED.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(DERIVED / f"common_mask_{site}_optical.npz",
                        common=common, dates=np.array(dates),
                        date_valid_fraction=date_valid_fraction)

    rows = []
    for k, date in enumerate(dates):
        stat, frac = aggregate_blocks(cube[k], common, statistic="median")
        for b in range(len(stat)):
            rows.append({"site": site, "block_id": b, "date": date,
                         "source": f"optical_{source}", "ndvi": stat[b],
                         "valid_frac": frac[b]})
    df = pd.DataFrame(rows)
    out = DERIVED / f"per_block_optical_{site}.csv"
    df.to_csv(out, index=False)
    print(f"Wrote {out} ({len(df)} rows)")
    return df


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--site", default="S0")
    ap.add_argument("--source", choices=["sentinel2", "landsat"],
                    default="sentinel2")
    ap.add_argument("--max-dates", type=int, default=None,
                    help="pilot: evenly-spaced subsample of dates")
    args = ap.parse_args()
    process(args.site, args.source, args.max_dates)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
