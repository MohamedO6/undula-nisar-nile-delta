#!/usr/bin/env python3
"""Step 04 — NISAR GCOV Provisional processing (Earthdata Login required).

Adapted from v1 pipeline/gcov_season.py (MohamedO6/Undula), with the v2
changes required by docs/ANALYSIS_PLAN_V2.md and SITES_AND_DESIGN.md:
  * per-block (500 m) summaries instead of one whole-window median;
  * aggregation on the IDENTICAL common mask written by step 02
    (common support — radar and optical see the same pixels);
  * all three summer-2026 tracks (129_A, 028_A, 007_D), one primary
    geometry per site-season, others kept as separate series;
  * per block-date: median HH (dB), HV (dB), HH-HV (dB), span (linear),
    per-pixel RVI median, and RVI computed from block medians (both
    aggregation orders reported — LITERATURE.md section 4, mechanism 3).

CREDENTIALS: this is the ONLY step that needs a NASA Earthdata Login.
The script checks, in order: (a) EARTHDATA_USERNAME/EARTHDATA_PASSWORD
environment variables being set, or (b) a ~/.netrc entry for
urs.earthdata.nasa.gov. It never prompts, never searches the filesystem
for credentials, and never prints credential values. If neither is
present it exits with code 2 and the message below.

Output: data/derived/per_block_nisar_<site>.csv
Usage:  python src/04_nisar.py --site S0 [--track 129_A] [--check-only]
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (NISAR_TRACKS, aggregate_blocks, rvi_from_linear, to_db)  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DERIVED = ROOT / "data" / "derived"
SHORT_NAME = "NISAR_L2_GCOV_PROVISIONAL_V1"
BASE = "/science/LSAR/GCOV/grids/frequencyA"
BLOCK = 5  # v1: 10 m GCOV pixels averaged 5x5 -> 50 m analysis cells

NO_CREDENTIALS_MSG = """\
ERROR: No Earthdata credentials found — step 04 cannot download NISAR data.

Checked (values never read or printed):
  1. environment variables EARTHDATA_USERNAME / EARTHDATA_PASSWORD
  2. ~/.netrc containing a machine entry for urs.earthdata.nasa.gov

To unblock (Mohamed, once, on this machine — do NOT share the password
in chat): create a free Earthdata Login at https://urs.earthdata.nasa.gov
and either run `earthaccess` login interactively in a terminal, or add
the urs.earthdata.nasa.gov entry to ~/.netrc. Then re-run this step.
Catalogue (01), optical (02) and Sentinel-1 (03) steps need no login.
"""


def credentials_available() -> str | None:
    """Return the earthaccess login strategy name, or None.

    Presence checks only: environment variable *names*, and host names
    in ~/.netrc (netrc host entries are not secret values themselves;
    passwords are never accessed by this function).
    """
    if os.environ.get("EARTHDATA_USERNAME") and os.environ.get("EARTHDATA_PASSWORD"):
        return "environment"
    netrc = Path.home() / ".netrc"
    if netrc.is_file():
        try:
            if "urs.earthdata.nasa.gov" in netrc.read_text(errors="ignore"):
                return "netrc"
        except OSError:
            pass
    return None


def block_mean(a: np.ndarray, k: int) -> np.ndarray:
    """v1 helper: average k x k native pixels to the 50 m analysis grid."""
    h, w = (a.shape[0] // k) * k, (a.shape[1] // k) * k
    a = a[:h, :w].reshape(h // k, k, w // k, k)
    return np.nanmean(a, axis=(1, 3))


def nisar_block_stats(hh50, hv50, mask):
    """Per-block NISAR indices on the common mask (pure; unit-testable).

    hh50/hv50 are linear gamma0 on the 50 m grid (GRID_N x GRID_N).
    Returns dict of per-block arrays.
    """
    valid = np.isfinite(hh50) & np.isfinite(hv50) & (hh50 > 0) & (hv50 > 0)
    use = valid & np.asarray(mask, dtype=bool)
    hh_db, _ = aggregate_blocks(to_db(hh50), use)
    hv_db, _ = aggregate_blocks(to_db(hv50), use)
    span, _ = aggregate_blocks(hh50 + hv50, use)
    rvi_pixel, frac = aggregate_blocks(rvi_from_linear(hh50, hv50), use)
    rvi_medians = rvi_from_linear(10 ** (hh_db / 10), 10 ** (hv_db / 10))
    return {"hh_db": hh_db, "hv_db": hv_db, "hh_minus_hv_db": hh_db - hv_db,
            "span_linear": span, "rvi_pixel_median": rvi_pixel,
            "rvi_from_medians": rvi_medians, "valid_frac": frac}


def load_common_mask(site: str) -> np.ndarray:
    p = DERIVED / f"common_mask_{site}_optical.npz"
    if not p.is_file():
        raise FileNotFoundError(
            f"{p} missing: run step 02 first so NISAR is summarised on "
            "the identical optical common mask (common-support rule).")
    with np.load(p) as z:
        return z["common"]


def process(site: str, tracks: list[str]) -> pd.DataFrame:
    strategy = credentials_available()
    if strategy is None:
        print(NO_CREDENTIALS_MSG, file=sys.stderr)
        raise SystemExit(2)
    import earthaccess
    import h5py
    from pyproj import Transformer

    auth = earthaccess.login(strategy=strategy)
    if not auth.authenticated:
        print(NO_CREDENTIALS_MSG, file=sys.stderr)
        raise SystemExit(2)
    from common import SITES
    s = SITES[site]
    mask = load_common_mask(site)
    results = earthaccess.search_data(
        short_name=SHORT_NAME,
        bounding_box=(s["lon"] - 0.12, s["lat"] - 0.11,
                      s["lon"] + 0.12, s["lat"] + 0.11),
        temporal=("2026-06-01", "2026-10-31"), count=500)
    groups: dict[str, list] = {}
    for g in results:
        p = g["umm"]["GranuleUR"].split("_")
        groups.setdefault(f"{p[5]}_{p[6]}", []).append(g)

    rows = []
    for track in tracks:
        # group keys are "129_A" / "028_A" / "007_D", built above from
        # granule-UR fields 5 and 6 (track number, direction)
        grans = sorted(groups.get(track, []),
                       key=lambda g: g["umm"]["GranuleUR"])
        for g in grans:
            ur = g["umm"]["GranuleUR"]
            date_raw = ur.split("_")[-6][:8]
            date = f"{date_raw[:4]}-{date_raw[4:6]}-{date_raw[6:]}"
            f = earthaccess.open([g])[0]
            with h5py.File(f, "r") as h:
                epsg = int(h[f"{BASE}/projection"][()])
                x = h[f"{BASE}/xCoordinates"][:]
                y = h[f"{BASE}/yCoordinates"][:]
                cx, cy = Transformer.from_crs(4326, epsg, always_xy=True).transform(
                    s["lon"], s["lat"])
                half = 10_000
                xi = np.where((x >= cx - half) & (x <= cx + half))[0]
                yi = np.where((y >= cy - half) & (y <= cy + half))[0]
                if len(xi) < 100 or len(yi) < 100:
                    print(f"{date} {track}: window not covered, skipped")
                    continue
                sl = (slice(yi[0], yi[-1] + 1), slice(xi[0], xi[-1] + 1))
                hh = h[f"{BASE}/HHHH"][sl].astype(np.float32)
                hv = h[f"{BASE}/HVHV"][sl].astype(np.float32)
            for a in (hh, hv):
                a[~np.isfinite(a) | (a <= 0)] = np.nan
            HH, HV = block_mean(hh, BLOCK), block_mean(hv, BLOCK)
            # NOTE: HH/HV are on the GCOV native grid cropped to the window;
            # aligning them cell-for-cell with the 50 m common mask requires
            # the grid-origin check in docs/PIPELINE.md (open item O-1).
            stats = nisar_block_stats(HH, HV, mask[:HH.shape[0], :HH.shape[1]]
                                      if HH.shape != mask.shape else mask)
            for b in range(len(stats["hh_db"])):
                rows.append({"site": site, "block_id": b, "date": date,
                             "source": "nisar_gcov_provisional",
                             "track": track, "granule": ur, **{
                                 k: stats[k][b] for k in
                                 ["hh_db", "hv_db", "hh_minus_hv_db",
                                  "span_linear", "rvi_pixel_median",
                                  "rvi_from_medians", "valid_frac"]}})
            print(f"{site} nisar {track} {date}: done", flush=True)
    df = pd.DataFrame(rows)
    out = DERIVED / f"per_block_nisar_{site}.csv"
    df.to_csv(out, index=False)
    print(f"Wrote {out} ({len(df)} rows)")
    return df


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--site", default="S0")
    ap.add_argument("--track", default=None,
                    help="single track, e.g. 129_A (default: all three)")
    ap.add_argument("--check-only", action="store_true",
                    help="report credential status and exit")
    args = ap.parse_args()
    if args.check_only:
        s = credentials_available()
        print(f"Earthdata credentials: {'available via ' + s if s else 'NOT available'}")
        return 0 if s else 2
    tracks = [args.track] if args.track else NISAR_TRACKS
    process(args.site, tracks)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
