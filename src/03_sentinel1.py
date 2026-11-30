#!/usr/bin/env python3
"""Step 03 — Sentinel-1 RTC benchmark (same pipeline, same blocks, same mask).

Per SITES_AND_DESIGN.md section 4.7: Sentinel-1 RTC gamma0 VV/VH from
Planetary Computer, reprojected to the identical 50 m grid and aggregated
to the identical 500 m blocks on the *optical common mask* written by
step 02 (if present), so the benchmark is paired, not a second study.

Per block-date: median VV (dB), VH (dB), and per-pixel C-band RVI
4*VH/(VV+VH) (linear) median — the direct analogue of the NISAR indices
computed in step 04.

Output: data/derived/per_block_sentinel1_<site>.csv
Pilot:  python src/03_sentinel1.py --site S0 --max-dates 3
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (SEASON_START, SEASON_END, aggregate_blocks, rvi_from_linear,  # noqa: E402
                    site_bbox, to_db)
from gridio import read_asset_on_grid, search_mpc, pick_evenly  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DERIVED = ROOT / "data" / "derived"


def s1_block_stats(vv_linear, vh_linear, mask):
    """Pure aggregation helper (unit-testable without raster IO)."""
    vv_db, _ = aggregate_blocks(to_db(vv_linear), mask)
    vh_db, _ = aggregate_blocks(to_db(vh_linear), mask)
    rvi, frac = aggregate_blocks(rvi_from_linear(vv_linear, vh_linear), mask)
    return vv_db, vh_db, rvi, frac


def load_common_mask(site: str) -> np.ndarray | None:
    p = DERIVED / f"common_mask_{site}_optical.npz"
    if p.is_file():
        with np.load(p) as z:
            return z["common"]
    return None


def process(site: str, max_dates: int | None) -> pd.DataFrame:
    items = search_mpc("sentinel-1-rtc", site_bbox(site),
                       SEASON_START, SEASON_END)
    # One item per date (first orbit) for the pilot/full benchmark series;
    # geometry selection is fixed in the frozen plan before full runs.
    by_date: dict[str, dict] = {}
    for i in sorted(items, key=lambda x: x["properties"]["datetime"]):
        by_date.setdefault(i["properties"]["datetime"][:10], i)
    items = [by_date[d] for d in sorted(by_date)]
    if max_dates:
        items = pick_evenly(items, max_dates)
    mask = load_common_mask(site)

    rows = []
    for item in items:
        date = item["properties"]["datetime"][:10]
        vv = read_asset_on_grid(item["assets"]["vv"]["href"], site)
        vh = read_asset_on_grid(item["assets"]["vh"]["href"], site)
        valid = np.isfinite(vv) & np.isfinite(vh) & (vv > 0) & (vh > 0)
        use_mask = valid if mask is None else (mask & valid)
        vv_db, vh_db, rvi, frac = s1_block_stats(
            np.where(valid, vv, np.nan), np.where(valid, vh, np.nan), use_mask)
        for b in range(len(vv_db)):
            rows.append({"site": site, "block_id": b, "date": date,
                         "source": "sentinel1_rtc", "vv_db": vv_db[b],
                         "vh_db": vh_db[b], "rvi_s1": rvi[b],
                         "valid_frac": frac[b]})
        print(f"{site} sentinel1 {date}: {valid.mean():.1%} valid cells",
              flush=True)
    df = pd.DataFrame(rows)
    out = DERIVED / f"per_block_sentinel1_{site}.csv"
    df.to_csv(out, index=False)
    print(f"Wrote {out} ({len(df)} rows)")
    return df


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--site", default="S0")
    ap.add_argument("--max-dates", type=int, default=None)
    args = ap.parse_args()
    process(args.site, args.max_dates)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
