#!/usr/bin/env python3
"""Step 01 — Public catalogue queries for all v2 sites (no credentials).

Queries, for every site S0-S4 and the summer-2026 season:
  * NASA CMR: NISAR L2 GCOV Provisional granules (NISAR_L2_GCOV_PROVISIONAL_V1)
  * Microsoft Planetary Computer STAC: sentinel-1-rtc, sentinel-2-l2a,
    landsat-c2-l2

Outputs (versioned, committed):
  data/derived/catalogues/<site>_<source>.json   per-site granule/item lists
  data/derived/catalogues/summary.json           counts, dates, query metadata

Run:  python src/01_catalogue.py [--sites S0,S1] [--season-start ...]
CMR and MPC search are fully public (docs/DATA_ACCESS.md section 2/3);
only product *download* (step 04) needs an Earthdata Login.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import SITES, SEASON_START, SEASON_END, site_bbox  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "derived" / "catalogues"
CATALOGUE_VERSION = "v2-2026-11-30"
CMR = "https://cmr.earthdata.nasa.gov/search/granules.json"
MPC = "https://planetarycomputer.microsoft.com/api/stac/v1"
GCOV_SHORT_NAME = "NISAR_L2_GCOV_PROVISIONAL_V1"
MPC_COLLECTIONS = ["sentinel-1-rtc", "sentinel-2-l2a", "landsat-c2-l2"]

# NISAR_L2_PR_GCOV_<cycle>_<track>_<dir>_<frame>_..._<start>_<end>_<CRID>_...
_GCOV_RE = re.compile(
    r"NISAR_L2_PR_GCOV_(\d+)_(\d+)_([AD])_(\d+)_(\d+)_([A-Z0-9]+)_")


def parse_cmr_granule(g: dict) -> dict:
    """Normalise one CMR granule record (pure function; unit-tested)."""
    title = g.get("title", "")
    m = _GCOV_RE.match(title)
    rec = {
        "granule_id": title,
        "date": (g.get("time_start") or "")[:10],
        "time_start": g.get("time_start"),
        "track": None, "direction": None, "frame": None, "cycle": None,
        "crid": None,
        "download_url": None,
    }
    if m:
        rec["cycle"] = int(m.group(1))
        rec["track"] = m.group(2)
        rec["direction"] = m.group(3)
        rec["frame"] = m.group(4)
    parts = title.split("_")
    for p in parts:  # CRID token e.g. P05023 (provisional) / P05036 (validated)
        if re.fullmatch(r"[PX]\d{5}", p):
            rec["crid"] = p
    for link in g.get("links", []):
        href = link.get("href", "")
        if href.endswith((".h5", ".hdf5")) and "data#" in (link.get("rel", "") + "#") \
                or href.endswith((".h5", ".hdf5")):
            rec["download_url"] = href
            break
    return rec


def parse_stac_item(item: dict, collection: str) -> dict:
    """Normalise one MPC STAC item (pure function; unit-tested)."""
    props = item.get("properties", {})
    return {
        "id": item.get("id"),
        "collection": collection,
        "date": (props.get("datetime") or "")[:10],
        "datetime": props.get("datetime"),
        "cloud_cover": props.get("eo:cloud_cover"),
        "platform": props.get("platform") or props.get("sat:platform_international_designator"),
        "orbit": props.get("sat:relative_orbit") or props.get("s1:relative_orbit"),
    }


def cmr_gcov(bbox, start: str, end: str, session: requests.Session) -> list[dict]:
    params = {
        "short_name": GCOV_SHORT_NAME,
        "bounding_box": ",".join(str(x) for x in bbox),
        "temporal": f"{start}T00:00:00Z,{end}T23:59:59Z",
        "page_size": 2000,
        "sort_key": "start_date",
    }
    r = session.get(CMR, params=params, timeout=60)
    r.raise_for_status()
    entries = r.json()["feed"]["entry"]
    return [parse_cmr_granule(g) for g in entries]


def mpc_search(collection: str, bbox, start: str, end: str,
               session: requests.Session) -> list[dict]:
    body = {
        "collections": [collection],
        "bbox": list(bbox),
        "datetime": f"{start}T00:00:00Z/{end}T23:59:59Z",
        "limit": 500,
    }
    items: list[dict] = []
    url = f"{MPC}/search"
    while url:
        r = session.post(url, json=body, timeout=60) if url.endswith("/search") \
            else session.get(url, timeout=60)
        r.raise_for_status()
        doc = r.json()
        items.extend(parse_stac_item(i, collection) for i in doc.get("features", []))
        url = None
        for link in doc.get("links", []):
            if link.get("rel") == "next":
                url = link.get("href")
    return items


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sites", default=",".join(SITES))
    ap.add_argument("--season-start", default=SEASON_START)
    ap.add_argument("--season-end", default=SEASON_END)
    args = ap.parse_args()

    session = requests.Session()
    session.headers.update({"User-Agent": "undula-paper/2.0 catalogue"})
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {
        "catalogue_version": CATALOGUE_VERSION,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "season": [args.season_start, args.season_end],
        "gcov_short_name": GCOV_SHORT_NAME,
        "sites": {},
    }
    for site_id in args.sites.split(","):
        bbox = site_bbox(site_id)
        site_sum: dict = {"bbox": [round(x, 4) for x in bbox], "sources": {}}
        jobs = [("nisar_gcov_provisional",
                 lambda: cmr_gcov(bbox, args.season_start, args.season_end, session))]
        for coll in MPC_COLLECTIONS:
            jobs.append((coll, lambda c=coll: mpc_search(
                c, bbox, args.season_start, args.season_end, session)))
        for source, fn in jobs:
            records = fn()
            payload = {
                "catalogue_version": CATALOGUE_VERSION,
                "site": site_id, "source": source,
                "season": [args.season_start, args.season_end],
                "bbox": [round(x, 4) for x in bbox],
                "count": len(records),
                "records": records,
            }
            (OUT / f"{site_id}_{source}.json").write_text(
                json.dumps(payload, indent=1) + "\n", encoding="utf-8")
            dates = sorted({r["date"] for r in records if r.get("date")})
            tracks = sorted({f"{r['track']}{r['direction']}"
                             for r in records if r.get("track")})
            site_sum["sources"][source] = {
                "count": len(records), "distinct_dates": len(dates),
                "first_date": dates[0] if dates else None,
                "last_date": dates[-1] if dates else None,
                "tracks": tracks or None,
            }
            print(f"{site_id} {source}: {len(records)} records, "
                  f"{len(dates)} dates", flush=True)
        summary["sites"][site_id] = site_sum
    (OUT / "summary.json").write_text(
        json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote catalogues to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
