"""RevA (§13) — all-sites Provisional-vs-Validated GCOV maturity check.

Extends src/07_maturity_check.py (S0 only) to every site S0-S4.
Search-only via earthaccess (netrc login already configured; no downloads):
searches the Validated collection NISAR_L2_GCOV_V1 over each site window
for the full season window plus the Validated release period
(2026-06-01 to 2026-11-30) and tests whether any Validated granule shares
track+date with any processed Provisional granule for that site
(processed set taken from data/derived/per_block_nisar_<site>.csv).

Output: results/tables/revA_maturity_all_sites.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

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
SITES_ALL = ["S0", "S1", "S2", "S3", "S4"]
TEMPORAL = ("2026-06-01", "2026-11-30")


def parse_granule_ur(ur: str) -> dict:
    parts = ur.split("_")
    track = None
    for i, tok in enumerate(parts[:-1]):
        if re.fullmatch(r"\d{3}", tok) and parts[i + 1] in ("A", "D"):
            track = f"{tok}_{parts[i + 1]}"
            break
    dt = next((t for t in parts if re.fullmatch(r"\d{8}T\d{6}", t)), None)
    crid = next((t for t in parts if re.fullmatch(r"[A-Z]\d{5}", t)), None)
    pol = next((t for t in parts if t in ("DHDH", "DHSD", "SHDH", "SHSD")), None)
    return {"granule": ur, "track": track,
            "date": (f"{dt[:4]}-{dt[4:6]}-{dt[6:8]}" if dt else None),
            "crid": crid, "polarisation_code": pol}


def main() -> int:
    import earthaccess
    strategy = n04.credentials_available()
    if strategy is None:
        raise SystemExit(n04.NO_CREDENTIALS_MSG)
    auth = earthaccess.login(strategy=strategy)
    if not auth.authenticated:
        raise SystemExit(n04.NO_CREDENTIALS_MSG)

    out: dict = {
        "validated_short_name": VALIDATED_SHORT_NAME,
        "temporal_search_window": list(TEMPORAL),
        "method": ("earthaccess search_data (search only, no downloads) per "
                   "site bounding box; like-for-like = Validated granule with "
                   "same track (NNN_A/D) and same acquisition date as a "
                   "processed Provisional granule in per_block_nisar_<site>.csv"),
        "sites": {},
    }
    any_pair = False
    for site in SITES_ALL:
        s = SITES[site]
        results = earthaccess.search_data(
            short_name=VALIDATED_SHORT_NAME,
            bounding_box=(s["lon"] - 0.12, s["lat"] - 0.11,
                          s["lon"] + 0.12, s["lat"] + 0.11),
            temporal=TEMPORAL, count=1000)
        found = [parse_granule_ur(g["umm"]["GranuleUR"]) for g in results]
        prov = pd.read_csv(DERIVED / f"per_block_nisar_{site}.csv",
                           usecols=["track", "date", "granule"])
        prov_pairs = set(zip(prov["track"], prov["date"]))
        prov_crids = sorted({next(t for t in g.split("_")
                                  if re.fullmatch(r"P\d{5}", t))
                             for g in prov["granule"].unique()})
        pairs = [g for g in found if (g["track"], g["date"]) in prov_pairs]
        any_pair = any_pair or bool(pairs)
        out["sites"][site] = {
            "n_validated_granules_found": len(found),
            "validated_crids": sorted({g["crid"] for g in found}),
            "validated_granules": found,
            "n_processed_provisional_granules": int(
                prov.drop_duplicates(["track", "granule"]).shape[0]),
            "provisional_crids": prov_crids,
            "provisional_track_dates": sorted(
                f"{t} {d}" for t, d in prov_pairs),
            "like_for_like_pairs": pairs,
            "status": "PAIR_FOUND" if pairs else "no_like_for_like_pair",
        }
        print(site, len(found), "validated;", len(pairs), "pairs", flush=True)
    out["any_like_for_like_pair_any_site"] = any_pair
    out["overall_status"] = ("PAIR_FOUND_FLAG_FOR_COORDINATOR" if any_pair
                             else "no_like_for_like_pair_any_site")
    RESULTS.mkdir(parents=True, exist_ok=True)
    with open(RESULTS / "revA_maturity_all_sites.json", "w") as f:
        json.dump(out, f, indent=1, default=str)
    print(json.dumps({"overall_status": out["overall_status"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
