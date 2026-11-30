"""Step 02b (part 2) — climate & land-cover confounders (design §4.5).

Completes the confounder ingestion that slots into step 05's adjusted
models (PIPELINE.md item O-3):

1. **SMAP L3 soil moisture** (design §4.5.1, the SM covariate for the D2
   moisture-attenuation test). Product SPL3SMP_E v006 — the *enhanced*
   9 km EASE-Grid 2.0 product (the base SPL3SMP is 36 km: verified
   2026-11-30 that zero of its pixel centres fall inside a 20 km site
   window, so it cannot serve as the design's 9 km covariate). AM
   overpass surface soil moisture, via earthaccess (Earthdata Login in
   ~/.netrc — the second credentialed step after 04). Per design, SM is
   a *site-date* covariate only: the value is the median of the 9 km
   pixels whose centres fall inside the site window — never block-level.
   -> data/derived/confounders_smap.csv (one row per site per season day;
   days without a granule or valid pixel are explicit NaN rows, so
   coverage is auditable). Access mechanics: granules are ~660 MB, so
   nothing is downloaded whole — an authenticated requests session
   (earthaccess.get_requests_https_session, which honours the sandbox
   egress proxy; fsspec/aiohttp streaming does not and fails TLS) reads
   only the needed HDF5 row chunks via HTTP Range requests. Pixel
   geometry is computed analytically from the EASE-Grid 2.0 definition
   (EPSG:6933; validated to 3 decimals against the file's own lat/lon
   arrays, which are only sparsely populated in this product). Daily
   L3 composites have genuine swath gaps (SMAP revisit is 2-3 days),
   so the AM series alone covers only part of the season; the loader
   therefore also exposes sm_daily = AM where available, else the PM
   (ascending) overpass, with the node recorded per row. Coverage is
   reported per site, never hidden. The UNDULA_ALLOW_UNSAFESSL flag is
   NEVER used here (credentialed transfer).
2. **ERA5 precipitation + 2 m temperature** (design §4.5.2), daily, per
   site. CDS-free route: the Open-Meteo Archive API, which serves ERA5
   (0.25°) daily aggregates at the site centre. Planetary Computer's
   era5-pds was checked first (2026-11-30): it holds monthly NetCDF
   files with hourly steps and has NO items for 2026, so it cannot
   supply this season. CHIRPS is not hosted on MPC. What was actually
   used is recorded in the CSV header — no silent substitution.
   -> data/derived/confounders_era5.csv; the loader additionally derives
   precipitation summed over inter-NISAR-acquisition intervals (§4.5.2).
3. **ESA WorldCover 2021 v200** (10 m, via Planetary Computer) — static
   mask/covariate per design §4.5.3: per-500 m-block class shares. It is
   a land-cover mask, NOT a crop map, and must not be described as one.
   -> data/derived/worldcover_shares.csv (long format; loader pivots).

Loader contract for downstream steps (05 adjusted models):

    from importlib import import_module
    conf = import_module("02b_confounders")
    smap  = conf.load_smap("S0")               # daily [date, sm_am, ...]
    smapn = conf.load_smap("S0", on="nisar")   # NISAR catalogue dates only
    era5  = conf.load_era5("S0")               # daily [date, precip_mm, t2m_*]
    iv    = conf.load_era5_intervals("S0")     # precip per NISAR interval
    wc    = conf.load_worldcover_shares("S0")  # [block, wc_cropland, ...]

Run order: `python src/02b_confounders.py [smap|era5|worldcover|all]`.
The worldcover build reads MPC COGs, so in the sandbox it needs
UNDULA_ALLOW_UNSAFESSL=1 (public data only); smap/era5 must run without it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (BLOCKS_PER_SIDE, EPSG, SEASON_END, SEASON_START, SITES,  # noqa: E402
                    aggregate_blocks, site_window_utm)

ROOT = Path(__file__).resolve().parents[1]
SMAP_OUT = ROOT / "data/derived/confounders_smap.csv"
ERA5_OUT = ROOT / "data/derived/confounders_era5.csv"
WC_OUT = ROOT / "data/derived/worldcover_shares.csv"
CATALOGUE_DIR = ROOT / "data/derived/catalogues"
ACCESS_DATE = "2026-11-30"
SEASON_DATES = pd.date_range(SEASON_START, SEASON_END, freq="D")

SMAP_SOURCE = ("SMAP Enhanced L3 Radiometer Global Daily Soil Moisture "
               "SPL3SMP_E v006 (NSIDC), AM overpass, 9 km EASE-Grid 2.0; "
               "via earthaccess (Earthdata Login), HTTP-Range subsetting, "
               f"accessed {ACCESS_DATE}")
ERA5_SOURCE = ("ERA5 daily precipitation_sum and 2 m temperature via the "
               "Open-Meteo Archive API (archive-api.open-meteo.com; ERA5 "
               "0.25 deg, site-centre point), accessed " + ACCESS_DATE +
               ". CDS-free route: Planetary Computer era5-pds checked "
               "2026-11-30 — monthly NetCDF, no 2026 items; CHIRPS not on MPC")
WC_SOURCE = ("ESA WorldCover 2021 v200, 10 m, via Planetary Computer "
             f"(esa-worldcover), accessed {ACCESS_DATE}")

WORLDCOVER_CLASSES = {
    10: "tree_cover", 20: "shrubland", 30: "grassland", 40: "cropland",
    50: "built_up", 60: "bare_sparse", 70: "snow_ice", 80: "water",
    90: "herbaceous_wetland", 95: "mangrove", 100: "moss_lichen",
}


# ------------------------------------------------------------------ shared
def nisar_dates(site_id: str) -> list[str]:
    """Acquisition dates for the site from the step-01 NISAR catalogue."""
    path = CATALOGUE_DIR / f"{site_id}_nisar_gcov_provisional.json"
    records = json.loads(path.read_text())["records"]
    return sorted({r["date"] for r in records})


def site_lonlat_bbox(site_id: str) -> tuple[float, float, float, float]:
    """Lon/lat bounding box of the site's UTM window (corner-transformed)."""
    from pyproj import Transformer
    left, bottom, right, top = site_window_utm(site_id)
    xs, ys = Transformer.from_crs(EPSG, 4326, always_xy=True).transform(
        [left, left, right, right], [bottom, top, bottom, top])
    return min(xs), min(ys), max(xs), max(ys)


# ------------------------------------------------------------------ SMAP
def site_pixel_stats(lat: np.ndarray, lon: np.ndarray, sm: np.ndarray,
                     bbox: tuple[float, float, float, float]
                     ) -> tuple[float, int, int]:
    """Median SM of valid pixels whose centres fall in bbox.

    Returns (median, n_valid, n_pixels_in_window). Fill values (<= -900)
    and non-physical values (> 1 m3/m3) are excluded. Pure function —
    unit-tested on synthetic arrays.
    """
    lo_x, lo_y, hi_x, hi_y = bbox
    inside = (lon >= lo_x) & (lon <= hi_x) & (lat >= lo_y) & (lat <= hi_y)
    vals = np.asarray(sm, dtype=np.float64)[inside]
    valid = vals[np.isfinite(vals) & (vals > -900.0) & (vals <= 1.0)]
    median = float(np.median(valid)) if valid.size else float("nan")
    return median, int(valid.size), int(inside.sum())


def _smap_date(granule) -> str:
    native = granule["meta"]["native-id"]  # SMAP_L3_SM_P_E_YYYYMMDD_...
    stamp = next(tok for tok in native.split("_")
                 if len(tok) == 8 and tok.isdigit())
    return f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}"


# EASE-Grid 2.0 global (EPSG:6933), 9 km posting of SPL3SMP_E.
# Origin/cell validated 2026-11-30 against the product's own lat/lon
# arrays (agreement to 3 decimals where those arrays are populated).
EASE_CELL_M = 9008.05
EASE_X0, EASE_Y0 = -17367530.445, 7314540.830  # left / top edge, metres


def ease_latlon(rows: np.ndarray, cols: np.ndarray
                ) -> tuple[np.ndarray, np.ndarray]:
    """Analytic pixel-centre (lat, lon) for EASE-Grid 2.0 (row, col)."""
    from pyproj import Transformer
    xs, ys = np.broadcast_arrays(
        EASE_X0 + (np.asarray(cols, dtype=float) + 0.5) * EASE_CELL_M,
        EASE_Y0 - (np.asarray(rows, dtype=float) + 0.5) * EASE_CELL_M)
    lon, lat = Transformer.from_crs(6933, 4326, always_xy=True).transform(xs, ys)
    return lat, lon


def site_pixel_indices(site_ids: list[str]) -> tuple[dict, tuple]:
    """Per-site flat pixel indices into a shared read band + band bounds.

    Returns ({site: (flat_idx_into_band, n_pixels)}, (r0, r1, c0, c1)).
    Pixel centres are computed analytically (see ease_latlon); a 1-pixel
    margin is added to the band.
    """
    bboxes = {s: site_lonlat_bbox(s) for s in site_ids}
    lo_x = min(b[0] for b in bboxes.values()) - 0.1
    lo_y = min(b[1] for b in bboxes.values()) - 0.1
    hi_x = max(b[2] for b in bboxes.values()) + 0.1
    hi_y = max(b[3] for b in bboxes.values()) + 0.1
    # generous row/col search box around the union of windows
    rows = np.arange(370, 420)[:, None]
    cols = np.arange(2220, 2310)[None, :]
    lat, lon = ease_latlon(rows, cols)
    in_union = (lon >= lo_x) & (lon <= hi_x) & (lat >= lo_y) & (lat <= hi_y)
    rr, cc = np.where(in_union)
    r0, r1 = int(rr.min()) + 370 - 1, int(rr.max()) + 370 + 2
    c0, c1 = int(cc.min()) + 2220 - 1, int(cc.max()) + 2220 + 2
    band_rows = np.arange(r0, r1)[:, None]
    band_cols = np.arange(c0, c1)[None, :]
    blat, blon = ease_latlon(band_rows, band_cols)
    out = {}
    for site in site_ids:
        b = bboxes[site]
        m = (blon >= b[0]) & (blon <= b[2]) & (blat >= b[1]) & (blat <= b[3])
        out[site] = (np.flatnonzero(m), int(m.sum()))
    return out, (r0, r1, c0, c1)


def valid_sm_stats(values: np.ndarray) -> tuple[float, int]:
    """(median, n_valid) of SM values with fill/non-physical removed."""
    vals = np.asarray(values, dtype=np.float64)
    valid = vals[np.isfinite(vals) & (vals > -900.0) & (vals <= 1.0)]
    median = float(np.median(valid)) if valid.size else float("nan")
    return median, int(valid.size)


class RangeReader(__import__("io").RawIOBase):
    """Seekable file-like over HTTP Range requests (authenticated session).

    Used to subset SPL3SMP_E granules (~660 MB) in place: h5py reads
    only the HDF5 chunks covering the requested hyperslab. Blocks are
    cached LRU; the session must come from
    earthaccess.get_requests_https_session() (proxy-honouring requests
    stack — fsspec/aiohttp bypasses the sandbox egress proxy).
    """

    def __init__(self, session, url: str, block: int = 1 << 18,
                 cache_blocks: int = 256):
        self._s, self.block = session, block
        self._cache: dict[int, bytes] = {}
        self._cache_blocks = cache_blocks
        self.pos = 0
        self.bytes_fetched = 0
        r = session.get(url, headers={"Range": "bytes=0-0"}, timeout=120)
        r.raise_for_status()
        self.size = int(r.headers["Content-Range"].split("/")[-1])
        # Reuse the post-redirect (pre-signed) URL for block fetches —
        # re-following the Earthdata redirect chain per Range request
        # roughly doubles the per-granule wall time (measured 2026-11-30:
        # ~40 s and ~6 MB transferred per granule with reuse).
        self.url = r.url

    def _blk(self, i: int) -> bytes:
        if i not in self._cache:
            a = i * self.block
            b = min(self.size, a + self.block) - 1
            r = self._s.get(self.url, headers={"Range": f"bytes={a}-{b}"},
                            timeout=300)
            if r.status_code != 206:
                raise OSError(f"Range request failed: HTTP {r.status_code}")
            self._cache[i] = r.content
            self.bytes_fetched += len(r.content)
            if len(self._cache) > self._cache_blocks:
                self._cache.pop(next(iter(self._cache)))
        return self._cache[i]

    def readinto(self, b) -> int:
        n, out = len(b), 0
        while out < n and self.pos < self.size:
            i, off = divmod(self.pos, self.block)
            blk = self._blk(i)
            take = min(n - out, len(blk) - off)
            b[out:out + take] = blk[off:off + take]
            self.pos += take
            out += take
        return out

    def seek(self, off: int, whence: int = 0) -> int:
        self.pos = (off if whence == 0 else self.pos + off if whence == 1
                    else self.size + off)
        return self.pos

    def tell(self) -> int:
        return self.pos

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True


def _write_smap_csv(done: dict, site_ids: list[str]) -> pd.DataFrame:
    rows = []
    for site in site_ids:
        nd = set(nisar_dates(site))
        for day in SEASON_DATES:
            date = day.strftime("%Y-%m-%d")
            am_med, am_n, pm_med, pm_n, n_pix = done.get(date, {}).get(
                site, (float("nan"), 0, float("nan"), 0, 0))
            if np.isfinite(am_med):
                daily, node = am_med, "AM"
            elif np.isfinite(pm_med):
                daily, node = pm_med, "PM"
            else:
                daily, node = float("nan"), ""
            rows.append({"site": site, "date": date, "sm_am": am_med,
                         "n_valid_pixels": am_n, "sm_pm": pm_med,
                         "n_valid_pixels_pm": pm_n, "sm_daily": daily,
                         "sm_node": node, "n_pixels_window": n_pix,
                         "on_nisar_date": date in nd})
    out = pd.DataFrame(rows)
    SMAP_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(SMAP_OUT, "w") as fh:
        fh.write(f"# source: {SMAP_SOURCE}\n")
        fh.write("# sm_am / sm_pm = median surface soil moisture (m3/m3) "
                 "of valid 9 km pixels with centres inside the site "
                 "window, AM (descending) / PM (ascending) overpass "
                 "(site-date covariate only, design 4.5.1 — never "
                 "block-level). sm_daily = sm_am where available, else "
                 "sm_pm (sm_node records which). NaN = no granule / "
                 "swath gap / no valid pixel that day; SMAP's 2-3 day "
                 "revisit leaves genuine gaps in daily composites\n")
        out.to_csv(fh, index=False)
    return out


def build_smap(site_ids: list[str] | None = None) -> pd.DataFrame:
    """Daily per-site SMAP AM soil moisture for the season -> SMAP_OUT.

    Subsets each granule in place via RangeReader (no whole-file
    downloads). The CSV is checkpointed after every granule, and dates
    already present with n_pixels_window > 0 are skipped on re-runs.
    """
    import earthaccess
    import h5py

    site_ids = site_ids or list(SITES)
    indices, (r0, r1, c0, c1) = site_pixel_indices(site_ids)
    for site in site_ids:
        print(f"SMAP {site}: {indices[site][1]} pixel centres in window",
              flush=True)
    done: dict[str, dict[str, tuple]] = {}
    if SMAP_OUT.exists():
        prev = pd.read_csv(SMAP_OUT, comment="#")
        prev = prev[prev["n_pixels_window"] > 0]
        for (site, date), row in prev.set_index(["site", "date"]).iterrows():
            done.setdefault(str(date), {})[site] = (
                row["sm_am"], int(row["n_valid_pixels"]), row["sm_pm"],
                int(row["n_valid_pixels_pm"]), int(row["n_pixels_window"]))

    earthaccess.login(strategy="netrc")
    bboxes = {s: site_lonlat_bbox(s) for s in site_ids}
    union = (min(b[0] for b in bboxes.values()), min(b[1] for b in bboxes.values()),
             max(b[2] for b in bboxes.values()), max(b[3] for b in bboxes.values()))
    granules = earthaccess.search_data(
        short_name="SPL3SMP_E", version="006",
        temporal=(SEASON_START, SEASON_END), bounding_box=union)
    by_date = {}
    for g in granules:
        by_date.setdefault(_smap_date(g), g)
    todo = [d for d in sorted(by_date) if d not in done]
    print(f"SMAP: {len(by_date)} granule days in season, "
          f"{len(done)} already done, {len(todo)} to subset", flush=True)

    session = earthaccess.get_requests_https_session()

    # Sequential on purpose: the earthaccess session is not usable from
    # multiple threads (verified 2026-11-30 — worker threads block
    # indefinitely in its auth/redirect handling), and per-thread
    # sessions with copied cookies hang in the URS flow. Sequential
    # subsetting runs at ~40 s per granule.
    for k, date in enumerate(todo, 1):
        url = by_date[date].data_links()[0]
        for attempt in (1, 2):
            try:
                reader = RangeReader(session, url)
                with h5py.File(reader, "r") as f:
                    band_am = f["Soil_Moisture_Retrieval_Data_AM/"
                                "soil_moisture"][r0:r1, c0:c1].ravel()
                    band_pm = f["Soil_Moisture_Retrieval_Data_PM/"
                                "soil_moisture_pm"][r0:r1, c0:c1].ravel()
                done[date] = {}
                for site in site_ids:
                    idx, n_pix = indices[site]
                    am_med, am_n = valid_sm_stats(band_am[idx])
                    pm_med, pm_n = valid_sm_stats(band_pm[idx])
                    done[date][site] = (am_med, am_n, pm_med, pm_n, n_pix)
                break
            except Exception as exc:  # noqa: BLE001 — retry once, then NaN
                print(f"SMAP {date}: attempt {attempt} failed ({exc})",
                      flush=True)
                if attempt == 2:
                    done[date] = {s: (float("nan"), 0, float("nan"), 0,
                                      indices[s][1]) for s in site_ids}
                else:
                    earthaccess.login(strategy="netrc")
                    session = earthaccess.get_requests_https_session()
        _write_smap_csv(done, site_ids)  # checkpoint after every granule
        print(f"SMAP: {k}/{len(todo)} days processed ({date})", flush=True)

    out = _write_smap_csv(done, site_ids)
    for site in site_ids:
        sub = out[out["site"] == site]
        print(f"SMAP {site}: AM coverage {sub['sm_am'].notna().mean():.1%}, "
              f"AM+PM coverage {sub['sm_daily'].notna().mean():.1%}")
    return out


# ------------------------------------------------------------------ ERA5
def interval_precip(daily: pd.DataFrame, dates: list[str],
                    season_start: str = SEASON_START) -> pd.DataFrame:
    """Precipitation summed over inter-acquisition intervals (design 4.5.2).

    For each date d in `dates` (ascending), sums daily precip over
    (previous date, d] — the first interval starts at season_start.
    Pure function of the daily frame — unit-tested.
    """
    daily = daily.assign(date=pd.to_datetime(daily["date"])).set_index("date")
    daily = daily["precip_mm"]
    rows, prev = [], pd.Timestamp(season_start) - pd.Timedelta(days=1)
    for d in sorted(dates):
        end = pd.Timestamp(d)
        window = daily[(daily.index > prev) & (daily.index <= end)]
        rows.append({"date": d, "precip_interval_mm": float(window.sum()),
                     "interval_days": int((end - prev).days)})
        prev = end
    return pd.DataFrame(rows)


def build_era5(site_ids: list[str] | None = None) -> pd.DataFrame:
    """Daily per-site ERA5 precip + T2m via Open-Meteo -> ERA5_OUT."""
    import requests
    site_ids = site_ids or list(SITES)
    frames = []
    for site in site_ids:
        s = SITES[site]
        r = requests.get(
            "https://archive-api.open-meteo.com/v1/archive",
            params={"latitude": s["lat"], "longitude": s["lon"],
                    "start_date": SEASON_START, "end_date": SEASON_END,
                    "daily": "temperature_2m_mean,temperature_2m_max,"
                             "temperature_2m_min,precipitation_sum",
                    "timezone": "UTC"},
            timeout=120)
        r.raise_for_status()
        d = r.json()["daily"]
        frames.append(pd.DataFrame({
            "site": site, "date": d["time"],
            "precip_mm": d["precipitation_sum"],
            "t2m_mean_c": d["temperature_2m_mean"],
            "t2m_max_c": d["temperature_2m_max"],
            "t2m_min_c": d["temperature_2m_min"],
        }))
        print(f"ERA5 {site}: {len(frames[-1])} days, season precip "
              f"{frames[-1]['precip_mm'].sum():.1f} mm")
    out = pd.concat(frames, ignore_index=True)
    ERA5_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(ERA5_OUT, "w") as fh:
        fh.write(f"# source: {ERA5_SOURCE}\n")
        fh.write("# daily aggregates at the site centre; precip_interval "
                 "sums over inter-NISAR intervals are derived by "
                 "load_era5_intervals() (design 4.5.2)\n")
        out.to_csv(fh, index=False)
    return out


# ------------------------------------------------------------------ WorldCover
def build_worldcover(site_ids: list[str] | None = None) -> pd.DataFrame:
    """Per-block WorldCover class shares for each site -> WC_OUT (long)."""
    from gridio import read_asset_on_grid, search_mpc
    site_ids = site_ids or list(SITES)
    items = search_mpc("esa-worldcover", (30.3, 30.5, 31.8, 31.4),
                       "2020-01-01", "2022-12-31")
    v200 = [i for i in items if "v200" in i["id"]]
    if not v200:
        raise RuntimeError("no WorldCover v200 item found on MPC")
    href = v200[0]["assets"]["map"]["href"]
    print(f"WorldCover item: {v200[0]['id']}")
    frames = []
    for site in site_ids:
        grid = read_asset_on_grid(href, site, resampling="nearest")
        ones = np.ones_like(grid, dtype=bool)
        for value, name in WORLDCOVER_CLASSES.items():
            share, _ = aggregate_blocks((grid == value).astype(float),
                                        ones, statistic="mean")
            frames.append(pd.DataFrame({
                "site": site,
                "block": np.arange(BLOCKS_PER_SIDE ** 2, dtype=int),
                "class_value": value, "class_name": name,
                "share": np.clip(share, 0.0, 1.0)}))
        cropland = frames[-len(WORLDCOVER_CLASSES) + 3]["share"].mean()
        print(f"WorldCover {site}: mean cropland share {cropland:.3f}")
    out = pd.concat(frames, ignore_index=True)
    WC_OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(WC_OUT, "w") as fh:
        fh.write(f"# source: {WC_SOURCE}\n")
        fh.write("# share = fraction of the block's 50 m cells in the "
                 "WorldCover class (10 m map read with nearest resampling "
                 "onto the site grid). Static land-cover mask/covariate "
                 "(design 4.5.3) — NOT a crop map\n")
        out.to_csv(fh, index=False)
    return out


# ------------------------------------------------------------------ loaders
def load_smap(site_id: str, on: str | None = None,
              path: Path = SMAP_OUT) -> pd.DataFrame:
    """Loader contract: daily SMAP series for one site (153 rows).

    Columns include sm_am (primary), sm_pm, and sm_daily (AM-preferred
    gap-filled series; sm_node records the node per row).
    on="nisar" restricts to the site's NISAR catalogue dates.
    """
    df = pd.read_csv(path, comment="#")
    df = df[df["site"] == site_id].reset_index(drop=True)
    if on == "nisar":
        df = df[df["on_nisar_date"]].reset_index(drop=True)
    return df


def load_era5(site_id: str, path: Path = ERA5_OUT) -> pd.DataFrame:
    """Loader contract: daily ERA5 series for one site (153 rows)."""
    df = pd.read_csv(path, comment="#")
    return df[df["site"] == site_id].reset_index(drop=True)


def load_era5_intervals(site_id: str, path: Path = ERA5_OUT) -> pd.DataFrame:
    """Loader contract: precip summed over inter-NISAR intervals."""
    daily = load_era5(site_id, path)
    out = interval_precip(daily, nisar_dates(site_id))
    out.insert(0, "site", site_id)
    return out


def load_worldcover_shares(site_id: str, path: Path = WC_OUT) -> pd.DataFrame:
    """Loader contract: per-block WorldCover shares, wide (1600 rows)."""
    df = pd.read_csv(path, comment="#")
    df = df[df["site"] == site_id]
    wide = df.pivot(index="block", columns="class_name",
                    values="share").reset_index()
    for name in WORLDCOVER_CLASSES.values():
        col = f"wc_{name}"
        wide[col] = wide[name] if name in wide else 0.0
    cols = ["block"] + [f"wc_{n}" for n in WORLDCOVER_CLASSES.values()]
    return wide[cols].sort_values("block").reset_index(drop=True)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("smap", "all"):
        build_smap()
    if which in ("era5", "all"):
        build_era5()
    if which in ("worldcover", "all"):
        build_worldcover()
