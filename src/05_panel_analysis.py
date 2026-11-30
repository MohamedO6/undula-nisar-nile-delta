#!/usr/bin/env python3
"""Step 05 — Panel statistics (SITES_AND_DESIGN.md sections 3.3, 4.1-4.6).

Reads the per-block tables from steps 02-04, matches radar dates to the
nearest optical date within +/-4 days (v1 rule; selection by date only),
and computes, per site and pooled:

  E1 (primary)  per-block Spearman rho_b (backscatter vs NDVI), summarised
                by median rho_b and a Fisher-z random-effects-style mean,
                with 2 km super-block bootstrap intervals (resample whole
                block time series within site).
  E2            regional (site-median series) Spearman, as v1, descriptive,
                printed with its effective number of dates.
  E4            per-block first differences pooled Spearman.
  RVI           RVI-NDVI association at regional and per-block level, and
                HH-HV trajectories (RVI investigation, design section 5).
  ESS           temporal ESS per block from AR(1) of within-block residual
                series; spatial design effect from super-block ICC.
  Mixed model   statsmodels MixedLM: NDVI ~ HV + HH, random intercept by
                block nested in site (if statsmodels is installed and the
                panel is large enough); failure is reported, not hidden.

Outputs: results/tables/panel_summary.json, results/tables/per_block_rho.csv
Usage:   python src/05_panel_analysis.py [--sites S0] [--sensor nisar|s1]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BLOCKS_PER_SIDE, MAX_DATE_GAP_DAYS, SUPERBLOCK_BLOCKS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DERIVED = ROOT / "data" / "derived"
TABLES = ROOT / "results" / "tables"
BOOTSTRAP_REPLICATES = 2000
RNG_SEED = 20261130  # recorded in the frozen plan (design 4.2 seed discipline)


# ---------------------------------------------------------------- matching
def match_dates(radar_dates, optical_dates, max_gap=MAX_DATE_GAP_DAYS):
    """v1 rule: for each radar date, nearest unused optical date within
    +/- max_gap days; ties prefer the earlier date. Pure; unit-tested."""
    import datetime as dt
    opt = sorted(dt.date.fromisoformat(d) for d in optical_dates)
    used, pairs = set(), {}
    for rd in sorted(radar_dates):
        r = dt.date.fromisoformat(rd)
        cands = [o for o in opt if o not in used and abs((o - r).days) <= max_gap]
        if cands:
            best = min(cands, key=lambda o: (abs((o - r).days), o))
            used.add(best)
            pairs[rd] = best.isoformat()
    return pairs


# ---------------------------------------------------------------- statistics
def spearman(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    good = np.isfinite(x) & np.isfinite(y)
    if good.sum() < 3 or np.ptp(x[good]) == 0 or np.ptp(y[good]) == 0:
        return None
    return float(spearmanr(x[good], y[good]).statistic)


def per_block_rho(panel: pd.DataFrame, xcol: str, ycol: str = "ndvi",
                  min_dates: int = 8) -> pd.DataFrame:
    """One Spearman rho per block across its dates (design 4.1)."""
    rows = []
    for (site, block), g in panel.groupby(["site", "block_id"]):
        g = g.dropna(subset=[xcol, ycol])
        if len(g) >= min_dates:
            rows.append({"site": site, "block_id": block,
                         "n_dates": len(g), "rho": spearman(g[xcol], g[ycol])})
    return pd.DataFrame(rows)


def fisher_z_mean(rhos: np.ndarray) -> tuple[float, float]:
    """Mean Fisher-z back-transformed, and its naive SE (design 4.1)."""
    r = np.clip(np.asarray(rhos, float), -0.999, 0.999)
    z = np.arctanh(r)
    return float(np.tanh(z.mean())), float(z.std(ddof=1) / np.sqrt(len(z)))


def superblock_id(block_id: int) -> int:
    br, bc = divmod(int(block_id), BLOCKS_PER_SIDE)
    return (br // SUPERBLOCK_BLOCKS) * (BLOCKS_PER_SIDE // SUPERBLOCK_BLOCKS) \
        + (bc // SUPERBLOCK_BLOCKS)


def superblock_bootstrap(rho_df: pd.DataFrame, replicates=BOOTSTRAP_REPLICATES,
                         seed=RNG_SEED) -> tuple[float, float]:
    """Resample 2 km super-blocks within site, carrying each block's whole
    series summary (rho_b) with it; percentile 95% interval for median rho."""
    rng = np.random.default_rng(seed)
    df = rho_df.dropna(subset=["rho"]).copy()
    df["superblock"] = df["block_id"].map(superblock_id)
    medians = []
    for _ in range(replicates):
        sampled = []
        # resample superblocks within site
        for site, g in df.groupby("site"):
            sbs = g["superblock"].unique()
            pick = rng.choice(sbs, size=len(sbs), replace=True)
            for sb in pick:
                sampled.append(g[g["superblock"] == sb])
        if sampled:
            medians.append(np.median(pd.concat(sampled)["rho"]))
    lo, hi = np.percentile(medians, [2.5, 97.5])
    return float(lo), float(hi)


def first_difference_rho(panel: pd.DataFrame, xcol: str,
                         ycol: str = "ndvi") -> float | None:
    """E4: pooled per-block first differences (design 3.3)."""
    dx, dy = [], []
    for _, g in panel.groupby(["site", "block_id"]):
        g = g.sort_values("date_radar").dropna(subset=[xcol, ycol])
        if len(g) >= 3:
            dx.extend(np.diff(g[xcol])); dy.extend(np.diff(g[ycol]))
    return spearman(dx, dy) if len(dx) >= 3 else None


def temporal_ess(panel: pd.DataFrame, ycol: str = "ndvi") -> dict:
    """Mean lag-1 autocorrelation of within-block anomalies and T_eff."""
    rhos, t_effs = [], []
    for _, g in panel.groupby(["site", "block_id"]):
        y = g.sort_values("date_radar")[ycol].dropna().to_numpy(float)
        if len(y) >= 5:
            a = y - y.mean()
            if a.std() > 0:
                r1 = float(np.corrcoef(a[:-1], a[1:])[0, 1])
                rhos.append(r1)
                t = len(y)
                t_effs.append(t * (1 - r1) / (1 + r1) if r1 < 1 else 0.0)
    return {"mean_lag1_autocorr": float(np.mean(rhos)) if rhos else None,
            "mean_T_eff_per_block": float(np.mean(t_effs)) if t_effs else None,
            "n_blocks_used": len(rhos)}


def mixed_effects(panel: pd.DataFrame, xcols: list[str]) -> dict:
    """NDVI ~ xcols with block random intercepts (statsmodels MixedLM)."""
    try:
        import statsmodels.formula.api as smf
        d = panel.dropna(subset=xcols + ["ndvi"]).copy()
        d["group"] = d["site"].astype(str) + ":" + d["block_id"].astype(str)
        if d["group"].nunique() < 20 or len(d) < 200:
            return {"status": "skipped: panel too small for MixedLM",
                    "n": int(len(d))}
        formula = "ndvi ~ " + " + ".join(xcols)
        fit = smf.mixedlm(formula, d, groups=d["group"]).fit(reml=True)
        return {"status": "ok", "formula": formula, "n": int(len(d)),
                "params": {k: float(v) for k, v in fit.params.items()},
                "pvalues": {k: float(v) for k, v in fit.pvalues.items()}}
    except Exception as exc:  # reported, never hidden (design discipline)
        return {"status": f"failed: {type(exc).__name__}: {exc}"}


# ---------------------------------------------------------------- assembly
def build_panel(site: str, sensor: str) -> pd.DataFrame | None:
    opt = DERIVED / f"per_block_optical_{site}.csv"
    rad = DERIVED / (f"per_block_nisar_{site}.csv" if sensor == "nisar"
                     else f"per_block_sentinel1_{site}.csv")
    if not opt.is_file() or not rad.is_file():
        return None
    o = pd.read_csv(opt)
    r = pd.read_csv(rad)
    pairs = match_dates(r["date"].unique(), o["date"].unique())
    r = r[r["date"].isin(pairs)].copy()
    r["optical_date"] = r["date"].map(pairs)
    m = r.merge(o, left_on=["site", "block_id", "optical_date"],
                right_on=["site", "block_id", "date"],
                suffixes=("_radar", "_optical"))
    return m


def analyse_site_sensor(site: str, sensor: str) -> dict | None:
    panel = build_panel(site, sensor)
    if panel is None or panel.empty:
        return None
    xcols = (["hv_db", "hh_db"] if sensor == "nisar" else ["vh_db", "vv_db"])
    primary = xcols[0]
    out: dict = {"site": site, "sensor": sensor,
                 "n_block_dates": int(len(panel)),
                 "n_blocks": int(panel["block_id"].nunique()),
                 "n_dates": int(panel["date_radar"].nunique())}
    regional = panel.groupby("date_radar").median(numeric_only=True)

    def variable_stats(col: str) -> dict:
        """E1 (per-block + bootstrap), E2 (regional) and E4 (first
        differences) for one radar variable against NDVI."""
        stats: dict = {}
        rdf = per_block_rho(panel, col)
        if not rdf.empty:
            lo, hi = superblock_bootstrap(rdf)
            zmean, zse = fisher_z_mean(rdf["rho"].dropna().to_numpy())
            stats["E1_per_block"] = {
                "median_rho_b": float(rdf["rho"].median()),
                "fisher_z_mean_rho": zmean, "fisher_z_se": zse,
                "superblock_bootstrap_95ci_median": [lo, hi],
                "n_blocks_with_rho": int(len(rdf))}
            rdf.to_csv(TABLES / f"per_block_rho_{site}_{sensor}_{col}.csv",
                       index=False)
        stats["E2_regional_spearman"] = spearman(regional[col],
                                                 regional["ndvi"])
        stats["E4_first_difference_spearman"] = first_difference_rho(
            panel, col)
        return stats

    out["variables"] = {}
    for col in xcols:
        out["variables"][col] = variable_stats(col)
    # Backwards-compatible headline keys for the primary variable.
    if "E1_per_block" in out["variables"][primary]:
        out["E1_primary"] = {"variable": primary,
                             **out["variables"][primary]["E1_per_block"]}
        per_block_rho(panel, primary).to_csv(
            TABLES / f"per_block_rho_{site}_{sensor}.csv", index=False)
    out["E2_regional"] = {
        "spearman_primary": out["variables"][primary]["E2_regional_spearman"],
        "n_dates": int(len(regional))}
    out["E4_first_difference"] = {
        "spearman_primary":
            out["variables"][primary]["E4_first_difference_spearman"]}
    if sensor == "nisar" and "rvi_pixel_median" in panel:
        out["RVI"] = {
            "regional_spearman_rvi_ndvi": spearman(
                regional["rvi_pixel_median"], regional["ndvi"]),
            "regional_spearman_hh_minus_hv_ndvi": spearman(
                regional["hh_minus_hv_db"], regional["ndvi"])}
        for col in ["rvi_pixel_median", "rvi_from_medians",
                    "hh_minus_hv_db"]:
            if col in panel:
                out["RVI"][col] = variable_stats(col)
    if sensor != "nisar" and "rvi_s1" in panel:
        out["RVI"] = {"rvi_s1": variable_stats("rvi_s1"),
                      "regional_spearman_rvi_ndvi": spearman(
                          regional["rvi_s1"], regional["ndvi"])}
    out["ESS"] = temporal_ess(panel)
    out["mixed_effects"] = mixed_effects(panel, xcols)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sites", default="S0")
    ap.add_argument("--sensor", choices=["nisar", "s1"], default="nisar")
    args = ap.parse_args()
    TABLES.mkdir(parents=True, exist_ok=True)
    sensor = "nisar" if args.sensor == "nisar" else "sentinel1"
    summary = {"seed": RNG_SEED, "bootstrap_replicates": BOOTSTRAP_REPLICATES,
               "results": []}
    for site in args.sites.split(","):
        res = analyse_site_sensor(site, sensor)
        if res is None:
            print(f"{site}/{sensor}: input tables missing — skipped "
                  "(run steps 02-04 first)")
            continue
        summary["results"].append(res)
        print(json.dumps(res, indent=1))
    (TABLES / "panel_summary.json").write_text(
        json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {TABLES / 'panel_summary.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
