"""Step 05b — audit-compliant panel analysis layer (docs/REVIEWER_AUDIT.md).

Implements what the adversarial reviewer audit (commit 59ec22a) requires of
step 05, on top of the base estimators in 05_panel_analysis.py:

1. ONE primary track per site for confirmatory results (S0: 129_A, the v1
   geometry, chosen on coverage); other tracks are sensitivity only and are
   never pooled into headline estimands or first differences.
2. The eligible crop panel of SITES_AND_DESIGN.md §3.1 is enforced in the
   primary analysis (>=50% WorldCover cropland; >=80% valid pixels on
   >=80% of matched dates), with the full analysis-set flow logged.
   Full-window results are sensitivity.
3. Double-anomaly E1 (block and site-date effects removed, audit C7),
   E3 between-block spatial association per phenological stage, the
   adjusted mixed model with confounders (SMAP soil moisture, ERA5
   antecedent precipitation, rice_share_2023 interaction), ESS reporting,
   and the D1-D6 discriminating tests with the §5.5 decision table applied
   as written.
4. The Sentinel-1 benchmark is paired on identical block-dates (same
   block, same matched optical date) with a paired Fisher-z difference.
5. The window is 40 x 40 = 1,600 blocks at 500 m (audit C4); nothing here
   assumes 400.
6. Per-date regional HH/HV in dB are tabulated (regional_db_*.csv) so the
   ~1.2 dB HH-HV differential behind the v1 RVI anomaly can be judged
   against Provisional-product uncertainty.

Outputs (results/): panel_audit_<site>.json, d_tests_<site>.csv,
regional_db_<site>_<track>.csv, paired_benchmark_<site>.json
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "panel05", Path(__file__).resolve().parent / "05_panel_analysis.py")
p05 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p05)

DERIVED = p05.DERIVED
RESULTS = p05.TABLES

# Primary NISAR track per site, frozen on coverage/quality only (audit
# C2; Analysis Plan v2.0 FROZEN 2026-12-01, item 3: most processed
# dates, ties toward ascending). Other tracks are sensitivity only.
PRIMARY_TRACK = {"S0": "129_A", "S1": "129_A", "S2": "007_D",
                 "S3": "129_A", "S4": "129_A"}
RICE_DOMINANT = 0.5   # rice_share_2023 >= 0.5 -> rice-dominant stratum
RICE_LOW = 0.2        # rice_share_2023 < 0.2  -> low-rice stratum


# ------------------------------------------------------------------ loaders
def _read_csv_comments(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, comment="#")


def load_block_covariates(site: str) -> pd.DataFrame:
    """Per-block WorldCover shares (cropland/water/built-up) + rice share."""
    wc = _read_csv_comments(DERIVED / "worldcover_shares.csv")
    wc = wc[wc["site"] == site]
    piv = (wc.pivot_table(index="block", columns="class_name",
                          values="share", aggfunc="first")
             .fillna(0.0).reset_index().rename(columns={"block": "block_id"}))
    rice = _read_csv_comments(DERIVED / "crop_shares_rice2023.csv")
    rice = rice[rice["site"] == site][["block", "rice_share_2023"]]
    piv = piv.merge(rice, left_on="block_id", right_on="block",
                    how="left").drop(columns=["block"])
    piv["rice_share_2023"] = piv["rice_share_2023"].fillna(0.0)
    return piv


def load_smap(site: str) -> pd.DataFrame:
    sm = _read_csv_comments(DERIVED / "confounders_smap.csv")
    sm = sm[sm["site"] == site][["date", "sm_daily"]]
    sm["date"] = pd.to_datetime(sm["date"])
    return sm


def load_era5(site: str) -> pd.DataFrame:
    er = _read_csv_comments(DERIVED / "confounders_era5.csv")
    er = er[er["site"] == site][["date", "precip_mm", "t2m_mean_c"]]
    er["date"] = pd.to_datetime(er["date"])
    return er.sort_values("date")


def antecedent_precip(era5: pd.DataFrame, dates: pd.Series,
                      days: int = 12) -> pd.Series:
    """Antecedent precipitation sum over the `days` before each date."""
    out = {}
    for d in pd.to_datetime(dates.unique()):
        w = era5[(era5["date"] > d - pd.Timedelta(days=days))
                 & (era5["date"] <= d)]
        out[d] = float(w["precip_mm"].sum()) if len(w) else np.nan
    return pd.to_datetime(dates).map(out)


# ------------------------------------------------------------- panel build
def _fix_valid_frac(panel: pd.DataFrame) -> pd.DataFrame:
    if "valid_frac" not in panel.columns and "valid_frac_radar" in panel:
        panel = panel.rename(columns={"valid_frac_radar": "valid_frac"})
    if "rvi_pixel_median" in panel.columns:  # NISAR panel standardisation
        panel = panel.copy()
        panel["rvi"] = panel["rvi_pixel_median"]
        panel["hv_lin"] = 10 ** (panel["hv_db"] / 10.0)
        panel["hh_lin"] = 10 ** (panel["hh_db"] / 10.0)
    return panel


def primary_panel(site: str, sensor: str = "nisar",
                  track: str | None = None) -> tuple[pd.DataFrame, dict]:
    """Audit-compliant primary panel + analysis-set flow counts."""
    panel = p05.build_panel(site, sensor)
    if panel is None or panel.empty:
        return pd.DataFrame(), {}
    panel = _fix_valid_frac(panel)
    flow: dict = {"gross_blocks_window": 1600}
    if sensor == "nisar":
        track = track or PRIMARY_TRACK.get(site)
        flow["primary_track"] = track
        panel = panel[panel["track"] == track].copy()
    flow["blocks_with_matched_dates"] = int(panel["block_id"].nunique())
    cov = load_block_covariates(site)
    panel = panel.merge(cov, on="block_id", how="left")
    # Eligibility (design §3.1): >=50% cropland; support evaluated
    # relative to the block's in-common-mask pixel share (the mask is the
    # common support): valid cells >= 80% of in-mask cells on >= 80% of
    # the block's matched dates, and >= 50% of the block inside the mask.
    mask_path = DERIVED / f"common_mask_{site}_optical.npz"
    if mask_path.is_file():
        mask = np.load(mask_path)["common"]
        share = (mask.reshape(40, 10, 40, 10).mean(axis=(1, 3))
                 .ravel())
        panel["mask_share"] = panel["block_id"].map(
            dict(enumerate(share)))
    else:
        panel["mask_share"] = 1.0
    rel_valid = panel["valid_frac"] / panel["mask_share"].clip(lower=1e-6)
    sup = (panel.assign(ok=rel_valid >= 0.8)
           .groupby("block_id")["ok"].mean())
    panel["support_ok"] = panel["block_id"].map(sup >= 0.8)
    crop_blocks = set(cov.loc[cov.get("cropland", 0) >= 0.5, "block_id"])
    flow["blocks_cropland_ge50"] = len(crop_blocks)
    panel["crop_eligible"] = (panel["block_id"].isin(crop_blocks)
                              & panel["support_ok"].fillna(False)
                              & (panel["mask_share"] >= 0.5))
    flow["blocks_crop_panel"] = int(
        panel.loc[panel["crop_eligible"], "block_id"].nunique())
    prim = panel[panel["crop_eligible"] & (panel["valid_frac"] >= 0.5)]
    counts = prim.groupby("block_id")["date_radar"].transform("count")
    prim = prim[counts >= 4].copy()
    flow["blocks_primary_panel_ge4dates"] = int(prim["block_id"].nunique())
    flow["block_dates_primary"] = int(len(prim))
    flow["dates_primary"] = int(prim["date_radar"].nunique())
    # Confounders at site-date level.
    smap = load_smap(site)
    prim["sm"] = pd.to_datetime(prim["date_radar"]).map(
        dict(zip(smap["date"], smap["sm_daily"])))
    era5 = load_era5(site)
    prim["precip12"] = antecedent_precip(era5, prim["date_radar"])
    prim["stratum"] = np.where(
        prim["rice_share_2023"] >= RICE_DOMINANT, "rice_dominant",
        np.where(prim["rice_share_2023"] < RICE_LOW, "low_rice", "mixed"))
    return prim, flow


def sensitivity_full_window(site: str, track: str | None = None
                            ) -> pd.DataFrame:
    panel = p05.build_panel(site, "nisar")
    if panel is None or panel.empty:
        return pd.DataFrame()
    panel = _fix_valid_frac(panel)
    track = track or PRIMARY_TRACK.get(site)
    panel = panel[panel["track"] == track]
    return panel[panel["valid_frac"] >= 0.5].copy()


# --------------------------------------------------------------- estimands
def fisher_summary(rhos: pd.Series, ns: pd.Series | None = None) -> dict:
    """Dependence-aware Fisher-z summary (audit C6): DerSimonian-Laird
    random effects with per-block sampling variances 1/(n_dates-3).

    Alignment of ns to rhos is POSITIONAL: callers pass both from the
    same rows. Label alignment (.loc) silently expands when block ids
    repeat across sites in a pooled panel (found by Workstream P);
    positional alignment is identical for single-site callers, whose
    block ids are unique."""
    r_all = rhos.to_numpy(dtype=float)
    n_all = (ns.to_numpy(dtype=float) if ns is not None else None)
    if n_all is not None and len(n_all) != len(r_all):
        raise ValueError("fisher_summary: ns and rhos length mismatch")
    keep = np.isfinite(r_all)
    r = r_all[keep]
    n = n_all[keep] if n_all is not None else None
    keep2 = np.abs(r) < 0.999
    r = r[keep2]
    if n is not None:
        n = n[keep2]
    if len(r) < 3:
        return {"n_blocks": int(len(r)), "median_rho": None}
    z = np.arctanh(r)
    if n is not None:
        var = 1.0 / np.maximum(n - 3.0, 1.0)
    else:
        var = np.full(len(z), 0.25)
    w = 1.0 / var
    mu_fixed = float(np.sum(w * z) / np.sum(w))
    q = float(np.sum(w * (z - mu_fixed) ** 2))
    denom = np.sum(w) - np.sum(w ** 2) / np.sum(w)
    tau2 = max(0.0, (q - (len(z) - 1)) / denom) if denom > 0 else 0.0
    wr = 1.0 / (var + tau2)
    mu = float(np.sum(wr * z) / np.sum(wr))
    se = float(np.sqrt(1.0 / np.sum(wr)))
    return {"n_blocks": int(len(z)), "median_rho": float(np.median(r)),
            "random_effects_rho": float(np.tanh(mu)),
            "random_effects_95ci": [float(np.tanh(mu - 1.96 * se)),
                                    float(np.tanh(mu + 1.96 * se))],
            "tau2_fisher_z": tau2}


def summarise_rdf(rdf: pd.DataFrame) -> dict:
    if rdf is None or rdf.empty:
        return {}
    rdf = rdf.set_index("block_id")
    return fisher_summary(rdf["rho"], rdf["n_dates"])


def double_anomaly_e1(panel: pd.DataFrame, xcol: str) -> dict:
    """E1 with block AND site-date effects removed (audit C7)."""
    d = panel[["block_id", "date_radar", xcol, "ndvi"]].dropna().copy()
    for c in (xcol, "ndvi"):
        d[c + "_a"] = (d[c] - d.groupby("block_id")[c].transform("mean")
                       - d.groupby("date_radar")[c].transform("mean")
                       + d[c].mean())
    rhos = {}
    ns = {}
    for b, g in d.groupby("block_id"):
        if len(g) >= 4:
            rho = stats.spearmanr(g[xcol + "_a"], g["ndvi_a"]).statistic
            if np.isfinite(rho):
                rhos[b] = rho
                ns[b] = len(g)
    out = fisher_summary(pd.Series(rhos), pd.Series(ns))
    if len(d) > 10:
        pooled = stats.spearmanr(d[xcol + "_a"], d["ndvi_a"])
        out["pooled_anomaly_spearman"] = float(pooled.statistic)
        out["n_block_dates"] = int(len(d))
    return out


def e3_spatial(panel: pd.DataFrame, xcol: str) -> dict:
    """E3: per-date across-block Spearman, summarised by season stage."""
    dates = sorted(panel["date_radar"].unique())
    thirds = np.array_split(np.array(dates), 3)
    stage_of = {}
    for name, grp in zip(("early", "mid", "late"), thirds):
        for d in grp:
            stage_of[d] = name
    rows = {}
    for d, g in panel.groupby("date_radar"):
        g = g.dropna(subset=[xcol, "ndvi"])
        if len(g) >= 20:
            rho = stats.spearmanr(g[xcol], g["ndvi"]).statistic
            if np.isfinite(rho):
                rows[d] = (stage_of[d], float(rho))
    out = {"per_date": {str(k): v[1] for k, v in rows.items()}}
    for stage in ("early", "mid", "late"):
        vals = [v[1] for v in rows.values() if v[0] == stage]
        if vals:
            out[stage] = {"n_dates": len(vals),
                          "median_rho": float(np.median(vals))}
    allv = [v[1] for v in rows.values()]
    if allv:
        out["overall_median_rho"] = float(np.median(allv))
    return out


# ------------------------------------------------------------- D2 / model
def fit_mixedlm(df: pd.DataFrame, adjusted: bool):
    import statsmodels.formula.api as smf
    cols = ["ndvi", "hv_db", "hh_db", "block_id"]
    formula = "ndvi ~ hv_db + hh_db"
    if adjusted:
        # Site-date covariates with no within-season variation (e.g.
        # summer precipitation ~ 0 in the Delta) would singularise the
        # fit; include only covariates that actually vary.
        extra = []
        for cov in ("sm", "precip12"):
            if cov in df and df[cov].std(skipna=True) > 1e-6:
                extra.append(cov)
        formula += "".join(f" + {c}" for c in extra)
        formula += " + rice_share_2023 + hv_db:rice_share_2023"
        cols += extra + ["rice_share_2023"]
    d = df[cols].dropna()
    if len(d) < 100 or d["block_id"].nunique() < 20:
        return None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = smf.mixedlm(formula, d, groups=d["block_id"]).fit(reml=False)
    except Exception:  # noqa: BLE001 - singular fits report as not fitted
        return None
    return m


def d2_attenuation(panel: pd.DataFrame, n_boot: int = 60,
                   seed: int = 7) -> dict:
    base = fit_mixedlm(panel, adjusted=False)
    adj = fit_mixedlm(panel, adjusted=True)
    if base is None or adj is None:
        return {"status": "not_fitted"}
    out = {"status": "fitted",
           "n_block_dates": int(len(panel.dropna(
               subset=["sm", "precip12"])))}
    for coef in ("hv_db", "hh_db"):
        b0, b1 = float(base.params[coef]), float(adj.params[coef])
        att = (b0 - b1) / b0 if b0 != 0 else np.nan
        out[coef] = {"beta_unadjusted": b0, "beta_adjusted": b1,
                     "attenuation_frac": float(att)}
    # Super-block bootstrap CI for the HH attenuation (audit M5).
    rng = np.random.default_rng(seed)
    panel = panel.copy()
    # super-block id from block grid position: block_id = row*40+col,
    # super-blocks are 4x4 blocks (2 km).
    panel["sb"] = [(b // 40) // 4 * 100 + (b % 40) // 4
                    for b in panel["block_id"]]
    sbs = panel["sb"].unique()
    atts = []
    for _ in range(n_boot):
        pick = rng.choice(sbs, size=len(sbs), replace=True)
        parts = []
        for j, sb in enumerate(pick):
            g = panel[panel["sb"] == sb].copy()
            g["block_id"] = g["block_id"] * 1000 + j
            parts.append(g)
        boot = pd.concat(parts)
        mb, ma = fit_mixedlm(boot, False), fit_mixedlm(boot, True)
        if mb is not None and ma is not None and mb.params["hh_db"] != 0:
            atts.append(float((mb.params["hh_db"] - ma.params["hh_db"])
                              / mb.params["hh_db"]))
    if len(atts) >= 10:
        lo, hi = np.percentile(atts, [2.5, 97.5])
        out["hh_db"]["attenuation_bootstrap_95ci"] = [float(lo), float(hi)]
        out["hh_db"]["n_boot_ok"] = len(atts)
    out["note"] = ("Attenuation/consistency test at site-date level (SMAP "
                   "9 km); NOT proof of mediation (audit M5). Irrigation "
                   "is unobserved.")
    return out


# ---------------------------------------------------------------- D tests
def d1_strata(panel: pd.DataFrame) -> dict:
    out = {}
    for stratum, g in panel.groupby("stratum"):
        e = {}
        for col in ("rvi", "hv_db", "hh_db"):
            rdf = p05.per_block_rho(g, col, min_dates=4)
            if not rdf.empty:
                e[col] = summarise_rdf(rdf)
        traj = (g.groupby("date_radar")[["hh_db", "hv_db", "rvi"]]
                .median().round(3))
        e["trajectory_median"] = {
            str(k): v.to_dict() for k, v in traj.iterrows()}
        e["n_blocks"] = int(g["block_id"].nunique())
        out[stratum] = e
    return out


def d3_flooding(panel: pd.DataFrame) -> dict:
    """HH excess in the rice flooding window, primary track only.

    Flooding/transplant window: Cyran calendar planting 15 May, flooding
    May-Jun; with the pre-specified +/-15 d tolerance the observable
    window closes 15 Jul. NISAR starts 23 Jun (left-censored, audit M7):
    window dates are the acquisitions on/before 2026-07-15.
    """
    rice = panel[panel["stratum"] == "rice_dominant"].copy()
    if rice.empty:
        return {"status": "no_rice_dominant_blocks"}
    import statsmodels.api as sm
    d = rice.dropna(subset=["hh_db", "ndvi"])
    X = sm.add_constant(d["ndvi"])
    fit = sm.OLS(d["hh_db"], X).fit()
    d["hh_excess"] = fit.resid
    window = pd.to_datetime(d["date_radar"]) <= pd.Timestamp("2026-07-15")
    out = {"status": "bounded_consistency_only_left_censored",
           "window_dates": sorted(
               d.loc[window, "date_radar"].astype(str).unique().tolist()),
           "mean_hh_excess_in_window_db": float(d.loc[window, "hh_excess"]
                                               .mean()),
           "mean_hh_excess_outside_db": float(d.loc[~window, "hh_excess"]
                                              .mean()),
           "n_rice_blocks": int(d["block_id"].nunique())}
    # +/-15 d calendar-shift sensitivity (reported, never selected).
    for label, close in (("shift_-15d", "2026-06-30"),
                         ("shift_+15d", "2026-07-30")):
        w = pd.to_datetime(d["date_radar"]) <= pd.Timestamp(close)
        if w.any() and (~w).any():
            out[label] = float(d.loc[w, "hh_excess"].mean()
                               - d.loc[~w, "hh_excess"].mean())
    out["in_minus_out_db"] = float(
        out["mean_hh_excess_in_window_db"]
        - out["mean_hh_excess_outside_db"])
    return out


def d5_controls(site: str) -> dict:
    """Non-crop control panels (audit M8): water and built-up blocks."""
    panel = p05.build_panel(site, "nisar")
    if panel is None or panel.empty:
        return {"status": "no_panel"}
    panel = _fix_valid_frac(panel)
    track = PRIMARY_TRACK.get(site)
    panel = panel[panel["track"] == track]
    cov = load_block_covariates(site)
    panel = panel.merge(cov, on="block_id", how="left")
    out = {}
    for name, col in (("water", "water"), ("urban", "built_up")):
        blocks = set(cov.loc[cov.get(col, 0) >= 0.5, "block_id"])
        g = panel[panel["block_id"].isin(blocks)]
        if g.empty:
            out[name] = {"status": "no_blocks"}
            continue
        reg = g.groupby("date_radar")["rvi"].median()
        rdf = p05.per_block_rho(g, "rvi", min_dates=4)
        fs = summarise_rdf(rdf)
        out[name] = {"n_blocks": int(g["block_id"].nunique()),
                     "rvi_regional_range": float(reg.max() - reg.min())
                     if len(reg) else None,
                     "rvi_ndvi_e1": fs,
                     "fail": bool(fs.get("median_rho") is not None
                                  and abs(fs["median_rho"]) > 0.5
                                  and (reg.max() - reg.min()) > 0.1)}
    return out


def d6_wcm(panel: pd.DataFrame) -> dict:
    """Water-cloud model term shares per stratum (audit M9: bounded,
    exploratory; inconclusive if intervals span both dominances)."""
    from scipy.optimize import least_squares
    cos_t = 0.8  # ~37 deg incidence, constant (geometry metadata pending)

    def model(p, W, SM):
        A, B, C, D = p
        tau2 = np.exp(-2 * B * W / cos_t)
        return A * W * cos_t * (1 - tau2) + tau2 * (C + D * SM)

    out = {}
    for stratum, g in panel.groupby("stratum"):
        res = {}
        for col in ("hv_lin", "hh_lin"):
            d = g.dropna(subset=[col, "ndvi", "sm"])
            if len(d) < 100:
                res[col] = {"status": "insufficient_data"}
                continue
            W = d["ndvi"].to_numpy()
            SMv = d["sm"].to_numpy()
            y = d[col].to_numpy()
            try:
                fit = least_squares(
                    lambda p: model(p, W, SMv) - y,
                    x0=[0.05, 0.5, 0.02, 0.1],
                    bounds=([0, 0, 0, 0], [2, 5, 2, 5]), max_nfev=4000)
                A, B, C, D = fit.x
                peak = d["date_radar"] == d.loc[d["ndvi"].idxmax(),
                                               "date_radar"]
                Wp = float(d.loc[peak, "ndvi"].median())
                SMp = float(d.loc[peak, "sm"].median())
                tau2 = np.exp(-2 * B * Wp / cos_t)
                veg = A * Wp * cos_t * (1 - tau2)
                soil = tau2 * (C + D * SMp)
                tot = veg + soil
                res[col] = {"status": "fitted",
                            "params_ABCD": [float(v) for v in fit.x],
                            "peak_veg_share": float(veg / tot) if tot else None,
                            "peak_soil_share": float(soil / tot) if tot else None,
                            "rmse": float(np.sqrt(np.mean(fit.fun ** 2)))}
            except Exception as exc:  # noqa: BLE001
                res[col] = {"status": f"fit_failed: {exc}"}
        out[stratum] = res
    out["_identifiability"] = (
        "NDVI is a VWC proxy and SM is site-date level; parameter intervals "
        "are wide by construction. D6 is exploratory; if veg/soil shares "
        "are near 0.5 or fits fail, D6 is recorded as inconclusive.")
    return out


def paired_benchmark(site: str, prim_nisar: pd.DataFrame) -> dict:
    """Paired NISAR vs Sentinel-1 on identical block-dates (audit C10)."""
    s1 = p05.build_panel(site, "s1")
    if s1 is None or s1.empty:
        return {"status": "no_s1_panel"}
    s1 = _fix_valid_frac(s1)
    cov = load_block_covariates(site)
    crop_blocks = set(cov.loc[cov.get("cropland", 0) >= 0.5, "block_id"])
    s1 = s1[s1["block_id"].isin(crop_blocks) & (s1["valid_frac"] >= 0.5)]
    a = prim_nisar[["block_id", "optical_date", "hv_db"]].rename(
        columns={"hv_db": "nisar_hv"})
    b = s1[["block_id", "optical_date", "vh_db", "ndvi"]].rename(
        columns={"vh_db": "s1_vh"})
    m = a.merge(b, on=["block_id", "optical_date"], how="inner")
    if m.empty:
        return {"status": "no_common_block_dates"}
    rhos = {}
    for blk, g in m.groupby("block_id"):
        if len(g) >= 4:
            rn = stats.spearmanr(g["nisar_hv"], g["ndvi"]).statistic
            rc = stats.spearmanr(g["s1_vh"], g["ndvi"]).statistic
            if np.isfinite(rn) and np.isfinite(rc):
                rhos[blk] = (rn, rc)
    if len(rhos) < 10:
        return {"status": "too_few_paired_blocks", "n": len(rhos)}
    rdf = pd.DataFrame(rhos, index=["nisar", "s1"]).T
    dz = np.arctanh(rdf["nisar"].clip(-0.999, 0.999)) - np.arctanh(
        rdf["s1"].clip(-0.999, 0.999))
    # Super-block bootstrap on the paired Fisher-z difference.
    rng = np.random.default_rng(11)
    rdf["sb"] = [(int(b) // 40) // 4 * 100 + (int(b) % 40) // 4
                 for b in rdf.index]
    sbs = rdf["sb"].unique()
    dz_map = dict(zip(rdf.index, dz))
    boots = []
    for _ in range(1000):
        pick = rng.choice(sbs, size=len(sbs), replace=True)
        vals = [dz_map[b] for sb in pick
                for b in rdf.index[rdf["sb"] == sb]]
        if vals:
            boots.append(float(np.mean(vals)))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"status": "paired",
            "n_paired_blocks": int(len(rdf)),
            "n_paired_block_dates": int(len(m)),
            "paired_optical_dates": sorted(
                m["optical_date"].astype(str).unique().tolist()),
            "nisar_hv_median_rho": float(rdf["nisar"].median()),
            "s1_vh_median_rho": float(rdf["s1"].median()),
            "paired_fisher_z_diff_mean": float(dz.mean()),
            "paired_fisher_z_diff_bootstrap_95ci": [float(lo), float(hi)],
            "note": ("Positive diff = NISAR HV tracks NDVI more strongly "
                     "than Sentinel-1 VH on identical block-dates. "
                     "Geometry: this variant uses the as-processed "
                     "Sentinel-1 series (first item per date, all dates) "
                     "and is the labelled sensitivity of Analysis Plan "
                     "v2.0 item 4; the confirmatory primary-geometry "
                     "benchmark is computed by src/05c_pooled_analysis.py. "
                     "NISAR: frozen primary track only.")}


def apply_decision_table(d1: dict, d2: dict, d3: dict, d5: dict,
                         d6: dict) -> dict:
    """§5.5 decision table applied as written; rows evaluated in order."""
    def rvi_med(stratum):
        try:
            return d1[stratum]["rvi"]["median_rho"]
        except Exception:  # noqa: BLE001
            return None
    rice_rvi = rvi_med("rice_dominant")
    low_rvi = rvi_med("low_rice")
    att_hh = (d2.get("hh_db", {}) or {}).get("attenuation_frac")
    d5_fail = any(v.get("fail") for v in d5.values() if isinstance(v, dict))
    soil_dom = False
    try:
        soil_dom = all(
            d6[s]["hv_lin"].get("peak_soil_share", 0) > 0.5
            for s in ("rice_dominant", "low_rice") if s in d6)
    except Exception:  # noqa: BLE001
        soil_dom = False
    checks = {
        "rvi_down_rice_only": bool(rice_rvi is not None and rice_rvi < 0
                                   and (low_rvi is None or low_rvi >= 0)),
        "rvi_down_all_strata": bool(rice_rvi is not None and rice_rvi < 0
                                    and low_rvi is not None and low_rvi < 0),
        "rvi_up_nonrice_down_rice": bool(rice_rvi is not None
                                        and rice_rvi < 0
                                        and low_rvi is not None
                                        and low_rvi > 0),
        "d3_hh_excess_in_window": bool(
            d3.get("in_minus_out_db", 0) and d3["in_minus_out_db"] > 0.3),
        "d2_hh_attenuation_ge50": bool(att_hh is not None and att_hh >= 0.5),
        "d2_hh_attenuation_partial_20_50": bool(
            att_hh is not None and 0.2 <= att_hh < 0.5),
        "d2_hv_robust_lt20": bool(
            (d2.get("hv_db", {}) or {}).get("attenuation_frac") is not None
            and d2["hv_db"]["attenuation_frac"] < 0.2),
        "d6_soil_dominant": soil_dom,
        "d5_controls_fail": bool(d5_fail),
    }
    if checks["d5_controls_fail"]:
        conclusion = ("Row 4: D5 controls fail — no mechanism claims; "
                      "paper reframed as methods/artefact report until "
                      "resolved.")
    elif (checks["rvi_up_nonrice_down_rice"] and checks["d2_hv_robust_lt20"]):
        conclusion = ("Row 3: Volume scattering confirmed for dryland "
                      "crops; rice is the exception requiring the H-DB "
                      "account.")
    elif (checks["rvi_down_rice_only"] and checks["d3_hh_excess_in_window"]
          and checks["d2_hh_attenuation_partial_20_50"]):
        conclusion = ("Row 1: Double-bounce/surface contribution in "
                      "flooded rice superimposed on a volume signal "
                      "elsewhere — the v1 anomaly is a rice-water "
                      "phenomenon.")
    elif (checks["rvi_down_all_strata"] and checks["d2_hh_attenuation_ge50"]
          and checks["d6_soil_dominant"]):
        conclusion = ("Row 2: The seasonal L-band signal is substantially "
                      "soil-moisture/irrigation-driven; NDVI agreement is "
                      "partly a shared-seasonality artefact — report as "
                      "such.")
    else:
        conclusion = ("No decision-table row fully matched at this "
                      "site alone; mechanism conclusions are bounded "
                      "accordingly and the pooled multi-site table "
                      "governs (Analysis Plan v2.0 item 13).")
    return {"checks": checks, "conclusion": conclusion}


# ------------------------------------------------------------------- main
def run_site(site: str) -> dict:
    prim, flow = primary_panel(site, "nisar")
    if prim.empty:
        return {"site": site, "status": "no_primary_panel"}
    out: dict = {"site": site, "sensor": "nisar",
                 "analysis_set_flow": flow,
                 "primary_track": PRIMARY_TRACK.get(site)}
    # Headline estimands on the eligible crop panel, primary track.
    for col in ("hv_db", "hh_db", "rvi"):
        rdf = p05.per_block_rho(prim, col, min_dates=4)
        e1 = summarise_rdf(rdf)
        if not rdf.empty:
            lo, hi = p05.superblock_bootstrap(rdf)
            e1["superblock_bootstrap_95ci_median"] = [lo, hi]
        out[f"E1_{col}"] = e1
        out[f"E1_double_anomaly_{col}"] = double_anomaly_e1(prim, col)
        out[f"E3_{col}"] = e3_spatial(prim, col)
    out["ESS_ndvi"] = p05.temporal_ess(prim)
    # E4 first differences on the crop panel.
    out["E4_hv_db"] = p05.first_difference_rho(prim, "hv_db")
    out["E4_hh_db"] = p05.first_difference_rho(prim, "hh_db")
    out["E4_rvi"] = p05.first_difference_rho(prim, "rvi")
    # Per-date HH/HV in dB (audit item 6).
    reg = (prim.groupby("date_radar")[["hh_db", "hv_db", "ndvi", "rvi"]]
           .median().round(3))
    reg_path = RESULTS / f"regional_db_{site}_{PRIMARY_TRACK.get(site)}.csv"
    reg.to_csv(reg_path)
    out["regional_db_csv"] = reg_path.name
    out["regional_db"] = {str(k): v.to_dict() for k, v in reg.iterrows()}
    hh_hv_diff = (reg["hh_db"] - reg["hv_db"])
    out["hh_minus_hv_db_by_date"] = {
        str(k): float(v) for k, v in hh_hv_diff.items()}
    # Full-window sensitivity (same track, no crop eligibility).
    full = sensitivity_full_window(site)
    if not full.empty:
        rdf = p05.per_block_rho(full, "rvi", min_dates=4)
        out["sensitivity_full_window_E1_rvi"] = summarise_rdf(rdf)
    # D tests.
    d1 = d1_strata(prim)
    d2 = d2_attenuation(prim)
    d3 = d3_flooding(prim)
    d5 = d5_controls(site)
    d6 = d6_wcm(prim)
    bench = paired_benchmark(site, prim)
    decision = apply_decision_table(d1, d2, d3, d5, d6)
    dtests = {"D1_ratio_trajectories_by_stratum": d1,
              "D2_moisture_attenuation": d2,
              "D3_flooding_window": d3,
              "D5_non_crop_controls": d5,
              "D6_wcm_term_shares": d6,
              "decision_table": decision}
    # D4: band comparison from the paired panels + D1 L-band trajectories.
    dtests["D4_band_comparison"] = {
        "status": "see paired_benchmark + D1 trajectories",
        "l_band_rvi_by_stratum": {s: d1[s].get("rvi") for s in d1},
        "paired_benchmark_status": bench.get("status")}
    out["paired_benchmark_s1"] = bench
    out["pooled_cross_site"] = {
        "status": "Pooled five-site estimates are computed by "
                  "src/05c_pooled_analysis.py (Analysis Plan v2.0 "
                  "item 13); this file is the per-site record.",
        "sites_included": [site]}
    with open(RESULTS / f"panel_audit_{site}.json", "w") as f:
        json.dump(out, f, indent=1, default=str)
    rows = []
    for name, val in dtests.items():
        rows.append({"test": name,
                     "summary": json.dumps(val, default=str)[:2000]})
    pd.DataFrame(rows).to_csv(RESULTS / f"d_tests_{site}.csv", index=False)
    with open(RESULTS / f"d_tests_{site}.json", "w") as f:
        json.dump(dtests, f, indent=1, default=str)
    out["d_tests_file"] = f"d_tests_{site}.json"
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sites", default="S0")
    args = ap.parse_args()
    for site in [s.strip() for s in args.sites.split(",") if s.strip()]:
        res = run_site(site)
        print(json.dumps({k: res.get(k) for k in
                          ("site", "status", "analysis_set_flow",
                           "E1_hv_db", "E1_hh_db", "E1_rvi",
                           "E1_double_anomaly_hv_db",
                           "paired_benchmark_s1")},
                         indent=1, default=str))


if __name__ == "__main__":
    main()
