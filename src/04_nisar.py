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

TRANSPORT (2026-11-30, first credentialed run): earthaccess.open()
(fsspec/aiohttp) cannot traverse this sandbox's egress proxy — aiohttp
ignores the proxy env vars and the direct TLS handshake fails
(SSL WRONG_VERSION_NUMBER), while requests/curl via the proxy work.
earthaccess is therefore used for login verification and catalogue
search only; granule bytes are streamed with ranged HTTPS GETs through
a requests session (RangeReader below), reading only the HDF5 chunks
h5py touches (~50 MB per date instead of the ~5.5 GB full granule).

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
from common import (CELL_M, EPSG, GRID_N, NISAR_TRACKS, aggregate_blocks,  # noqa: E402
                    rvi_from_linear, site_window_utm, to_db)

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


def daac_session(strategy: str):
    """requests session authenticated for ASF DAAC ranged downloads.

    Credential values are loaded from the netrc file / environment by
    the standard library and attached to the session only — never
    printed, logged or returned.
    """
    import requests
    s = requests.Session()
    if strategy == "netrc":
        import netrc as netrc_mod
        auth = netrc_mod.netrc().authenticators("urs.earthdata.nasa.gov")
        if auth is None:
            raise SystemExit(2)
        s.auth = (auth[0], auth[2])
    elif strategy == "environment":
        s.auth = (os.environ["EARTHDATA_USERNAME"],
                  os.environ["EARTHDATA_PASSWORD"])
    else:  # pragma: no cover - guarded by credentials_available()
        raise ValueError(f"unknown strategy {strategy}")
    return s


class RangeReader:
    """Seekable read-only file-like over HTTPS Range requests.

    Lets h5py read window slices of a ~5.5 GB GCOV granule through the
    egress proxy (requests honours the proxy env vars; fsspec/aiohttp
    does not). Fetches fixed-size blocks on demand with a small cache.
    """

    # 4 MiB blocks with retries: 16 MiB blocks were tried and the
    # egress proxy broke transfers mid-body (IncompleteRead at
    # 12.8/16.8 MiB, 2026-11-30). Smaller bodies + per-block retry
    # (below) trade more GETs for a run that survives broken transfers.
    BLOCK = 4 * 1024 * 1024
    CACHE_BLOCKS = 16
    GET_ATTEMPTS = 6

    def __init__(self, session, url: str):
        self._s = session
        self._url = url
        self._pos = 0
        self._cache: dict[int, bytes] = {}
        r = session.get(url, headers={"Range": "bytes=0-0"}, timeout=120)
        r.raise_for_status()
        self._size = int(r.headers["Content-Range"].rsplit("/", 1)[1])
        r.close()

    # -- file-like protocol used by h5py --------------------------------
    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self._pos

    def seek(self, offset, whence=0):
        if whence == 0:
            self._pos = offset
        elif whence == 1:
            self._pos += offset
        elif whence == 2:
            self._pos = self._size + offset
        return self._pos

    def flush(self):
        pass

    def close(self):
        self._cache.clear()

    def _block(self, idx: int) -> bytes:
        if idx not in self._cache:
            start = idx * self.BLOCK
            end = min(self._size, start + self.BLOCK) - 1
            want = end - start + 1
            last_exc: Exception | None = None
            for attempt in range(self.GET_ATTEMPTS):
                try:
                    r = self._s.get(
                        self._url,
                        headers={"Range": f"bytes={start}-{end}"},
                        timeout=300)
                    r.raise_for_status()
                    if len(r.content) != want:
                        raise IOError(
                            f"short read: {len(r.content)} of {want} bytes")
                    if len(self._cache) >= self.CACHE_BLOCKS:
                        self._cache.pop(next(iter(self._cache)))
                    self._cache[idx] = r.content
                    break
                except Exception as exc:  # proxied transfers break; retry
                    last_exc = exc
                    import time
                    time.sleep(min(30, 2 ** attempt * 2))
            else:
                raise IOError(
                    f"RangeReader: block {idx} failed after "
                    f"{self.GET_ATTEMPTS} attempts") from last_exc
        return self._cache[idx]

    def readinto(self, b) -> int:
        want = len(b)
        got = 0
        while got < want and self._pos < self._size:
            blk = self._pos // self.BLOCK
            off = self._pos % self.BLOCK
            chunk = self._block(blk)
            take = min(want - got, len(chunk) - off)
            if take <= 0:
                break
            b[got:got + take] = chunk[off:off + take]
            self._pos += take
            got += take
        return got

    def read(self, n: int = -1) -> bytes:
        if n is None or n < 0:
            n = self._size - self._pos
        buf = bytearray(n)
        got = self.readinto(buf)
        return bytes(buf[:got])


def block_mean(a: np.ndarray, k: int) -> np.ndarray:
    """v1 helper: average k x k native pixels to the 50 m analysis grid.

    Retained for the v1 regression tests only — NOT used in process()
    since the O-1 fix (below): naive cropping + block_mean assumes the
    native grid origin coincides with the analysis grid, which a real
    granule does not guarantee.
    """
    h, w = (a.shape[0] // k) * k, (a.shape[1] // k) * k
    a = a[:h, :w].reshape(h // k, k, w // k, k)
    return np.nanmean(a, axis=(1, 3))


# ------------------------------------------------------- O-1 alignment
def target_grid_transform(site: str):
    """Affine of the site's 50 m analysis grid (row 0 = north), exactly
    as step 02 writes it via gridio (from_origin(left, top, 50, 50))."""
    from rasterio.transform import from_origin
    left, bottom, right, top = site_window_utm(site)
    return from_origin(left, top, CELL_M, CELL_M)


def assert_grid_aligned(array: np.ndarray, transform, site: str) -> None:
    """O-1 assertion: an array claimed to be on the analysis grid must
    have shape (GRID_N, GRID_N) and the site's target transform, so it
    aligns cell-for-cell with the step-02 common mask. Raises ValueError
    otherwise — a silent shape slice (the pre-fix behaviour) is a bug."""
    if array.shape != (GRID_N, GRID_N):
        raise ValueError(
            f"grid alignment: shape {array.shape} != ({GRID_N}, {GRID_N})")
    target = target_grid_transform(site)
    got = tuple(transform)[:6]
    want = tuple(target)[:6]
    if not np.allclose(got, want, atol=1e-6):
        raise ValueError(
            f"grid alignment: transform {got} != target {want}")


def grid_offset_m(x_centers: np.ndarray, y_centers: np.ndarray,
                  site: str) -> tuple[float, float]:
    """Offset (m) of native-grid cell centres from analysis-grid cell
    centres, folded into [-CELL_M/2, CELL_M/2]. Zero means the native
    grid happens to be co-registered with the analysis grid; any other
    value is the misregistration a naive crop + block_mean would bake
    into every block statistic."""
    left, bottom, right, top = site_window_utm(site)
    def fold(v: float) -> float:
        return float((v + CELL_M / 2) % CELL_M - CELL_M / 2)
    ox = fold(float(x_centers[0]) - (left + CELL_M / 2))
    oy = fold(float(y_centers[0]) - (top - CELL_M / 2))
    return ox, oy


def native_transform(x_centers: np.ndarray, y_centers: np.ndarray):
    """Affine for a GCOV slice whose axes are pixel-centre coordinates
    (x ascending, y typically descending — signed spacings handle both)."""
    from rasterio.transform import Affine
    dx = float(x_centers[1] - x_centers[0])
    dy = float(y_centers[1] - y_centers[0])
    return Affine(dx, 0.0, float(x_centers[0]) - dx / 2,
                  0.0, dy, float(y_centers[0]) - dy / 2)


def reproject_to_grid(array: np.ndarray, src_transform, src_epsg: int,
                      site: str) -> np.ndarray:
    """Average-resample a native-grid array onto the site's exact 50 m
    analysis grid and assert the result is aligned (O-1)."""
    from rasterio.crs import CRS
    from rasterio.warp import Resampling, reproject
    dst = np.full((GRID_N, GRID_N), np.nan, dtype=np.float32)
    dst_transform = target_grid_transform(site)
    reproject(array.astype(np.float32), dst,
              src_transform=src_transform, src_crs=CRS.from_epsg(src_epsg),
              dst_transform=dst_transform, dst_crs=CRS.from_epsg(EPSG),
              src_nodata=np.nan, dst_nodata=np.nan,
              resampling=Resampling.average)
    assert_grid_aligned(dst, dst_transform, site)
    return dst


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
    session = daac_session(strategy)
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

    from rasterio.warp import transform_bounds
    left, bottom, right, top = site_window_utm(site)
    # Incremental, restart-resilient output: rows are appended after
    # every granule, and granules already present in the output CSV are
    # skipped on re-runs (a killed run loses at most one granule).
    out = DERIVED / f"per_block_nisar_{site}.csv"
    done_keys: set[tuple[str, str]] = set()
    if out.is_file():
        prev = pd.read_csv(out, usecols=["track", "granule"])
        done_keys = set(zip(prev["track"], prev["granule"]))
        print(f"resuming: {len(done_keys)} granules already in {out.name}",
              flush=True)
    rows = []
    alignment_reported: set[str] = set()
    for track in tracks:
        # group keys are "129_A" / "028_A" / "007_D", built above from
        # granule-UR fields 5 and 6 (track number, direction)
        grans = sorted(groups.get(track, []),
                       key=lambda g: g["umm"]["GranuleUR"])
        for g in grans:
            ur = g["umm"]["GranuleUR"]
            if (track, ur) in done_keys:
                print(f"{site} nisar {track} {ur}: already done, skipped",
                      flush=True)
                continue
            date_raw = ur.split("_")[-6][:8]
            date = f"{date_raw[:4]}-{date_raw[4:6]}-{date_raw[6:]}"
            urls = [u for u in g.data_links() if u.endswith(".h5")]
            if not urls:
                print(f"{date} {track}: no .h5 data link, skipped")
                continue
            f = RangeReader(session, urls[0])
            with h5py.File(f, "r") as h:
                epsg = int(h[f"{BASE}/projection"][()])
                x = h[f"{BASE}/xCoordinates"][:]
                y = h[f"{BASE}/yCoordinates"][:]
                # Window bounds in the granule's own CRS, expanded by
                # 150 m so average-resampling has full edge support.
                gx0, gy0, gx1, gy1 = transform_bounds(
                    EPSG, epsg, left, bottom, right, top, densify_pts=21)
                pad = 150.0
                xi = np.where((x >= gx0 - pad) & (x <= gx1 + pad))[0]
                yi = np.where((y >= min(gy0, gy1) - pad)
                              & (y <= max(gy0, gy1) + pad))[0]
                if len(xi) < 100 or len(yi) < 100:
                    print(f"{date} {track}: window not covered, skipped")
                    continue
                sl = (slice(yi[0], yi[-1] + 1), slice(xi[0], xi[-1] + 1))
                hh = h[f"{BASE}/HHHH"][sl].astype(np.float32)
                hv = h[f"{BASE}/HVHV"][sl].astype(np.float32)
                src_transform = native_transform(x[xi], y[yi])
                native_dx = float(x[1] - x[0])
                native_dy = float(y[1] - y[0])
            for a in (hh, hv):
                a[~np.isfinite(a) | (a <= 0)] = np.nan
            if track not in alignment_reported:
                # Offset must come from the FULL coordinate arrays:
                # folding a slice's first centre modulo CELL_M depends
                # on where the slice starts and is not the grid offset.
                ox, oy = grid_offset_m(x, y, site) \
                    if epsg == EPSG else (float("nan"), float("nan"))
                print(f"O-1 alignment {track}: granule EPSG {epsg}, "
                      f"native spacing {native_dx:.1f} x {native_dy:.1f} m, "
                      f"native-vs-analysis centre offset "
                      f"({ox:.1f}, {oy:.1f}) m; HH/HV average-resampled "
                      f"onto the exact analysis grid and asserted "
                      f"({GRID_N}x{GRID_N}, target transform).", flush=True)
                alignment_reported.add(track)
            # O-1 fix: resample onto the exact analysis grid (asserted
            # inside reproject_to_grid) instead of v1's crop + block_mean,
            # whose implicit origin assumption misregisters blocks by the
            # offset printed above.
            HH = reproject_to_grid(hh, src_transform, epsg, site)
            HV = reproject_to_grid(hv, src_transform, epsg, site)
            stats = nisar_block_stats(HH, HV, mask)
            granule_rows = [{"site": site, "block_id": b, "date": date,
                             "source": "nisar_gcov_provisional",
                             "track": track, "granule": ur, **{
                                 k: stats[k][b] for k in
                                 ["hh_db", "hv_db", "hh_minus_hv_db",
                                  "span_linear", "rvi_pixel_median",
                                  "rvi_from_medians", "valid_frac"]}}
                            for b in range(len(stats["hh_db"]))]
            rows.extend(granule_rows)
            # Append immediately: a killed run loses at most the
            # granule in flight, and the resume logic above skips
            # everything already on disk.
            pd.DataFrame(granule_rows).to_csv(
                out, mode="a", header=not out.is_file()
                or out.stat().st_size == 0, index=False)
            done_keys.add((track, ur))
            print(f"{site} nisar {track} {date}: done", flush=True)
    df = pd.DataFrame(rows)
    print(f"Step 04 {site}: {len(df)} new rows appended to {out}")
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
