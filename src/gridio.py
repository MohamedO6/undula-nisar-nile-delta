"""Raster IO: read Planetary Computer COG windows onto the site 50 m grid.

Adapted from the v1 approach (Undula pipeline/season_check.py read_window):
read only the window intersecting the site, reproject with averaging to the
fixed EPSG:32636 50 m grid (400 x 400), never download whole scenes.
Requires rasterio + planetary-computer (see requirements.txt).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import EPSG, GRID_N, CELL_M, site_window_utm  # noqa: E402


def read_asset_on_grid(href: str, site_id: str,
                       resampling: str = "average") -> np.ndarray:
    """Read one COG asset, reprojected to the site's 50 m grid (float32)."""
    import planetary_computer
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject, transform_bounds
    from rasterio.windows import Window, from_bounds
    import math

    left, bottom, right, top = site_window_utm(site_id)
    signed = planetary_computer.sign(href)
    import certifi
    import os
    # Prefer the environment's CA bundle (corporate/sandbox egress proxies
    # with custom CAs set SSL_CERT_FILE); fall back to certifi (as v1 did).
    ca_bundle = os.environ.get("SSL_CERT_FILE") or certifi.where()
    options = {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
               "GDAL_HTTP_CAINFO": ca_bundle,
               "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".TIF,.tif,.tiff,.TIFF,.jp2",
               "GDAL_HTTP_TIMEOUT": "60", "GDAL_HTTP_MAX_RETRY": "2",
               "GDAL_HTTP_RETRY_DELAY": "2"}
    if os.environ.get("UNDULA_ALLOW_UNSAFESSL") == "1":
        # Sandbox/CI egress proxies whose MITM CA chain GDAL's OpenSSL
        # rejects even via GDAL_HTTP_CAINFO. Opt-in only, public data only;
        # never set this for credentialed (Earthdata) transfers.
        options["GDAL_HTTP_UNSAFESSL"] = "YES"
    with rasterio.Env(**options):
        with rasterio.open(signed) as src:
            box = transform_bounds(EPSG, src.crs, left, bottom, right, top,
                                   densify_pts=21)
            win = from_bounds(*box, src.transform)
            win = Window(math.floor(win.col_off), math.floor(win.row_off),
                         math.ceil(win.col_off + win.width) - math.floor(win.col_off),
                         math.ceil(win.row_off + win.height) - math.floor(win.row_off))
            data = src.read(1, window=win, boundless=True, fill_value=0)
            native_transform = src.window_transform(win)
            native_crs = src.crs
    target = np.full((GRID_N, GRID_N), np.nan, dtype=np.float32)
    dst_transform = from_origin(left, top, CELL_M, CELL_M)
    reproject(data.astype(np.float32), target,
              src_transform=native_transform, src_crs=native_crs,
              dst_transform=dst_transform, dst_crs=EPSG,
              src_nodata=np.nan, dst_nodata=np.nan,
              resampling=getattr(Resampling, resampling))
    return target


def search_mpc(collection: str, bbox, start: str, end: str,
               max_items: int | None = None) -> list[dict]:
    """Full STAC items (with assets) from Planetary Computer search."""
    import requests
    items, url, body = [], "https://planetarycomputer.microsoft.com/api/stac/v1/search", {
        "collections": [collection], "bbox": list(bbox),
        "datetime": f"{start}T00:00:00Z/{end}T23:59:59Z", "limit": 500}
    session = requests.Session()
    while url:
        r = session.post(url, json=body, timeout=60) if body else session.get(url, timeout=60)
        r.raise_for_status()
        doc = r.json()
        items.extend(doc.get("features", []))
        url, body = None, None
        for link in doc.get("links", []):
            if link.get("rel") == "next":
                url = link.get("href")
        if max_items and len(items) >= max_items:
            break
    return items


def pick_evenly(items: list[dict], n: int) -> list[dict]:
    """Pick n items evenly spaced in date order (pilot subsampling rule:
    deterministic, date-based only — never outcome-based)."""
    items = sorted(items, key=lambda i: i["properties"]["datetime"])
    if len(items) <= n:
        return items
    idx = np.linspace(0, len(items) - 1, n).round().astype(int)
    return [items[i] for i in sorted(set(idx))]
