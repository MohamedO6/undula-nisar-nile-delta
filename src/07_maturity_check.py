"""Step 07 — Provisional-vs-Validated GCOV maturity sensitivity check.

Analysis Plan v2.0 (FROZEN 2026-12-01) item 11. The confirmatory
analysis uses Provisional GCOV (CRID P05023) for summer 2026; Validated
GCOV (NISAR_L2_GCOV_V1, CRID P05036+) covers acquisitions from
2026-10-21 onward. This step:

1. Searches Validated GCOV over S0 (Oct-Nov 2026) and specifically for
   track 129_A on 2026-10-21 — S0's final Provisional acquisition.
2. If a Validated granule shares track AND date with a processed
   Provisional granule, processes it through step 04's identical
   grid/mask/block machinery and reports per-block HH/HV differences.
3. Otherwise records that no like-for-like maturity comparison is
   possible for summer 2026, with the limitation sentence for the
   manuscript.

Credentials: Earthdata via the pipeline's normal netrc route (step
04's helpers); values are never printed or stored.

Output: results/tables/maturity_check_S0.json (+ per-block difference
CSV when a comparison pair exists).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "nisar04", Path(__file__).resolve().parent / "04_nisar.py")
n04 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(n04)

from common import SITES  # noqa: E402

DERIVED = n04.DERIVED
RESULTS = Path(__file__).resolve().parent.parent / "results" / "tables"
VALIDATED_SHORT_NAME = "NISAR_L2_GCOV_V1"
SITE = "S0"
TARGET_TRACK, TARGET_DATE = "129_A", "2026-10-21"

LIMITATION_NO_PAIR = (
    "The seasonal analysis uses Provisional GCOV throughout: no "
    "Validated granule shares a track and acquisition date with any "
    "processed Provisional granule over the study window (Validated "
    "coverage of the window begins after the final Provisional "
    "acquisition), so a like-for-like Provisional-vs-Validated "
    "comparison is not possible for summer 2026; product-maturity "
    "effects therefore cannot be bounded empirically in this study "
    "and are carried as a stated limitation.")


def parse_granule_ur(ur: str) -> dict:
    """Track/date/CRID from a GCOV granule UR (all maturities share
    the NISAR_L2_PR_GCOV_<cycle>_<track>_<dir>_... layout)."""
    parts = ur.split("_")
    track = None
    for i, tok in enumerate(parts[:-1]):
        if re.fullmatch(r"\d{3}", tok) and parts[i + 1] in ("A", "D"):
            track = f"{tok}_{parts[i + 1]}"
            break
    dt = next((t for t in parts if re.fullmatch(r"\d{8}T\d{6}", t)),
              None)
    crid = next((t for t in parts if re.fullmatch(r"[A-Z]\d{5}", t)),
                None)
    return {"granule": ur, "track": track,
            "date": (f"{dt[:4]}-{dt[4:6]}-{dt[6:8]}" if dt else None),
            "crid": crid}


def search_validated() -> list[dict]:
    import earthaccess
    strategy = n04.credentials_available()
    if strategy is None:
        raise SystemExit(n04.NO_CREDENTIALS_MSG)
    auth = earthaccess.login(strategy=strategy)
    if not auth.authenticated:
        raise SystemExit(n04.NO_CREDENTIALS_MSG)
    s = SITES[SITE]
    results = earthaccess.search_data(
        short_name=VALIDATED_SHORT_NAME,
        bounding_box=(s["lon"] - 0.12, s["lat"] - 0.11,
                      s["lon"] + 0.12, s["lat"] + 0.11),
        temporal=("2026-10-01", "2026-11-30"), count=500)
    return [parse_granule_ur(g["umm"]["GranuleUR"]) | {"_obj": g}
            for g in results]


def process_validated_granule(g) -> pd.DataFrame:
    """Step 04's machinery, unchanged: ranged HDF5 read, average
    resampling onto the exact analysis grid, block stats on the
    common mask."""
    import h5py
    from rasterio.warp import transform_bounds
    from common import EPSG, site_window_utm
    strategy = n04.credentials_available()
    session = n04.daac_session(strategy)
    mask = n04.load_common_mask(SITE)
    left, bottom, right, top = site_window_utm(SITE)
    urls = [u for u in g.data_links() if u.endswith(".h5")]
    f = n04.RangeReader(session, urls[0])
    with h5py.File(f, "r") as h:
        epsg = int(h[f"{n04.BASE}/projection"][()])
        x = h[f"{n04.BASE}/xCoordinates"][:]
        y = h[f"{n04.BASE}/yCoordinates"][:]
        gx0, gy0, gx1, gy1 = transform_bounds(
            EPSG, epsg, left, bottom, right, top, densify_pts=21)
        pad = 150.0
        xi = np.where((x >= gx0 - pad) & (x <= gx1 + pad))[0]
        yi = np.where((y >= min(gy0, gy1) - pad)
                      & (y <= max(gy0, gy1) + pad))[0]
        sl = (slice(yi[0], yi[-1] + 1), slice(xi[0], xi[-1] + 1))
        hh = h[f"{n04.BASE}/HHHH"][sl].astype(np.float32)
        hv = h[f"{n04.BASE}/HVHV"][sl].astype(np.float32)
        src_transform = n04.native_transform(x[xi], y[yi])
    for a in (hh, hv):
        a[~np.isfinite(a) | (a <= 0)] = np.nan
    HH = n04.reproject_to_grid(hh, src_transform, epsg, SITE)
    HV = n04.reproject_to_grid(hv, src_transform, epsg, SITE)
    stats = n04.nisar_block_stats(HH, HV, mask)
    return pd.DataFrame({
        "block_id": np.arange(len(stats["hh_db"])),
        "hh_db_validated": stats["hh_db"],
        "hv_db_validated": stats["hv_db"],
        "rvi_pixel_median_validated": stats["rvi_pixel_median"],
        "valid_frac_validated": stats["valid_frac"]})


def main() -> int:
    out: dict = {"site": SITE, "plan_item": "Analysis Plan v2.0 item 11",
                 "validated_short_name": VALIDATED_SHORT_NAME,
                 "target": {"track": TARGET_TRACK, "date": TARGET_DATE}}
    found = search_validated()
    out["validated_granules_over_site_oct_nov_2026"] = [
        {k: g[k] for k in ("granule", "track", "date", "crid")}
        for g in found]
    target_hits = [g for g in found if g["track"] == TARGET_TRACK
                   and g["date"] == TARGET_DATE]
    out["validated_129A_on_2026-10-21_exists"] = bool(target_hits)

    prov = pd.read_csv(DERIVED / f"per_block_nisar_{SITE}.csv")
    prov_pairs = set(zip(prov["track"], prov["date"]))
    pairs = [g for g in found
             if (g["track"], g["date"]) in prov_pairs]
    out["like_for_like_pairs"] = [
        {k: g[k] for k in ("granule", "track", "date", "crid")}
        for g in pairs]

    if not pairs:
        out["status"] = "no_like_for_like_pair"
        out["limitation_sentence"] = LIMITATION_NO_PAIR
        RESULTS.mkdir(parents=True, exist_ok=True)
        with open(RESULTS / "maturity_check_S0.json", "w") as f:
            json.dump(out, f, indent=1, default=str)
        print(json.dumps({k: out[k] for k in (
            "validated_129A_on_2026-10-21_exists", "status")}, indent=1))
        return 0

    # Compare on the target pair if present, else the first pair.
    g = target_hits[0] if target_hits else pairs[0]
    info = {k: g[k] for k in ("granule", "track", "date", "crid")}
    out["comparison_granule"] = info
    val = process_validated_granule(g["_obj"])
    p = prov[(prov["track"] == g["track"]) & (prov["date"] == g["date"])][
        ["block_id", "hh_db", "hv_db", "rvi_pixel_median", "valid_frac"]]
    m = p.merge(val, on="block_id", how="inner")
    m["hh_diff_db"] = m["hh_db_validated"] - m["hh_db"]
    m["hv_diff_db"] = m["hv_db_validated"] - m["hv_db"]
    m["rvi_diff"] = m["rvi_pixel_median_validated"] - m["rvi_pixel_median"]
    csv_path = RESULTS / f"maturity_diff_S0_{g['track']}_{g['date']}.csv"
    m.to_csv(csv_path, index=False)
    both = m.dropna(subset=["hh_diff_db", "hv_diff_db"])
    summ = {}
    for col in ("hh_diff_db", "hv_diff_db", "rvi_diff"):
        v = both[col].dropna()
        summ[col] = {"n_blocks": int(len(v)),
                     "median": float(v.median()),
                     "mean": float(v.mean()),
                     "p10": float(v.quantile(0.10)),
                     "p90": float(v.quantile(0.90))}
    out["status"] = "compared"
    out["difference_summary_validated_minus_provisional"] = summ
    out["difference_csv"] = csv_path.name
    out["note"] = ("Differences are per-block median gamma0 (dB) on the "
                   "identical common mask and grid. ASF advises against "
                   "mixing maturities in one series; this check bounds "
                   "the maturity effect only.")
    RESULTS.mkdir(parents=True, exist_ok=True)
    with open(RESULTS / "maturity_check_S0.json", "w") as f:
        json.dump(out, f, indent=1, default=str)
    print(json.dumps({"status": out["status"], "comparison": info,
                      "summary": summ}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
