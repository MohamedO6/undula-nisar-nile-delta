#!/usr/bin/env python3
"""Step 09c — Work Package C (POST HOC / exploratory): crop layers, site
contrasts, Sentinel-1 benchmark tolerance, resolution/mask sensitivities.

Revision instructions 2026-12-01 sections 4, 8, 11, 14. NEW files only
(prefix revC_); frozen results and manuscript files are never touched.
Every output is labelled POST HOC / exploratory. Satellite-derived layers
are never treated as ground truth; the 2026 rice proxy built here is a
consistency/sensitivity stratifier only (see docs/REVISION_WPC.md).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(
        name, Path(__file__).resolve().parent / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


p05c = _load("c05c", "05c_pooled_analysis.py")
p05b = p05c.p05b
p05 = p05c.p05
DERIVED = p05.DERIVED
RESULTS = p05.TABLES
SITES = ["S0", "S1", "S2", "S3", "S4"]
LABEL = "POST HOC / exploratory (Work Package C, 2026-12-01)"
rng_global = np.random.default_rng(20261201)


def fs(rhos, ns=None):
    return p05b.fisher_summary(pd.Series(np.asarray(rhos, float)),
                               pd.Series(np.asarray(ns, float))
                               if ns is not None else None)


def stratum_of(share, lo, hi):
    return np.where(share >= hi, "rice_dominant",
                    np.where(share < lo, "low_rice", "mixed"))


def d1_from_rhos(rho_df, share_col, lo=0.2, hi=0.5):
    """rho_df: site, block_id, rho, n_dates, + share_col. Returns
    per-stratum RE summaries pooled and per site, plus pooled contrast
    (rice_dominant RE rho - low_rice RE rho)."""
    out = {"pooled": {}, "per_site": {}}
    d = rho_df.dropna(subset=["rho"]).copy()
    d["stratum"] = stratum_of(d[share_col].to_numpy(float), lo, hi)
    for scope, dd in [("pooled", d)] + [(s, d[d.site == s]) for s in SITES]:
        tgt = out["pooled"] if scope == "pooled" else out["per_site"].setdefault(scope, {})
        for st, g in dd.groupby("stratum"):
            tgt[st] = fs(g["rho"], g["n_dates"])
    rd = out["pooled"].get("rice_dominant", {}).get("random_effects_rho")
    lr = out["pooled"].get("low_rice", {}).get("random_effects_rho")
    out["pooled_contrast_rice_minus_low"] = (
        float(rd - lr) if rd is not None and lr is not None else None)
    return out


# ============================================================ panels (cached)
def get_primary_panels():
    panels = {}
    for s in SITES:
        prim, flow = p05b.primary_panel(s, "nisar")
        panels[s] = prim
    return panels


def per_block_rvi_rhos(panels):
    """Per-block E1 RVI rhos (frozen definition: panel['rvi']) + shares."""
    rows = []
    for s, prim in panels.items():
        rdf = p05.per_block_rho(prim, "rvi", min_dates=4)
        cov = prim.groupby("block_id").first().reset_index()
        rdf = rdf.merge(cov[["block_id", "rice_share_2023"]],
                        on="block_id", how="left")
        rdf["site"] = s
        rows.append(rdf)
    return pd.concat(rows, ignore_index=True)


# ============================================================ 1. crop proxy
def build_proxy():
    """Per-block features from retained S1 + optical series only.

    Features (per 500 m block, all 1600 blocks per site):
      vh_min_early : min Sentinel-1 VH (dB) over 1 Jun-31 Jul dates
      vh_rise      : median VH Aug-Sep minus vh_min_early (canopy growth
                     after an early-season low = flooding-then-growth)
      vv_min_early : min Sentinel-1 VV (dB) over 1 Jun-31 Jul
      ndvi_peak    : max Sentinel-2 NDVI over the season
      ndvi_peak_doy: day of year of ndvi_peak (first occurrence)
    Rule-based probability: each feature is mapped to [0,1] by clipping
    between the 10th and 90th percentiles of that feature over the
    CALIBRATION blocks only (S0+S1 blocks with rice_share_2023>=0.5 or
    <0.2), oriented so rice-like values score high (low early VH/VV,
    large VH rise, high peak NDVI, late peak). proxy = mean of the five
    mapped components. Thresholds/percentiles are frozen on S0/S1
    calibration blocks, then applied unchanged to all sites.
    """
    feats = []
    for s in SITES:
        s1 = pd.read_csv(DERIVED / f"per_block_sentinel1_{s}.csv")
        opt = pd.read_csv(DERIVED / f"per_block_optical_{s}.csv")
        s1["date"] = pd.to_datetime(s1["date"])
        opt["date"] = pd.to_datetime(opt["date"])
        early = s1[(s1.date >= "2026-06-01") & (s1.date <= "2026-07-31")]
        mid = s1[(s1.date >= "2026-08-01") & (s1.date <= "2026-09-30")]
        g = early.groupby("block_id").agg(
            vh_min_early=("vh_db", "min"), vv_min_early=("vv_db", "min"))
        g["vh_mid"] = mid.groupby("block_id")["vh_db"].median()
        g["vh_rise"] = g["vh_mid"] - g["vh_min_early"]
        idx = opt.dropna(subset=["ndvi"]).groupby("block_id")["ndvi"].idxmax()
        pk = opt.loc[idx, ["block_id", "ndvi", "date"]].set_index("block_id")
        g["ndvi_peak"] = pk["ndvi"]
        g["ndvi_peak_doy"] = pk["date"].dt.dayofyear
        g["site"] = s
        feats.append(g.reset_index())
    f = pd.concat(feats, ignore_index=True)
    rice = pd.read_csv(DERIVED / "crop_shares_rice2023.csv", comment="#")
    f = f.merge(rice.rename(columns={"block": "block_id"}),
                on=["site", "block_id"], how="left")
    calib = f[(f.site.isin(["S0", "S1"])) &
              ((f.rice_share_2023 >= 0.5) | (f.rice_share_2023 < 0.2))]
    # orientation: +1 means larger feature = more rice-like
    orient = {"vh_min_early": -1, "vv_min_early": -1, "vh_rise": 1,
              "ndvi_peak": 1, "ndvi_peak_doy": 1}
    scales = {}
    for col, o in orient.items():
        lo, hi = calib[col].quantile([0.1, 0.9])
        scales[col] = [float(lo), float(hi), o]
        v = (f[col] - lo) / max(hi - lo, 1e-9)
        if o < 0:
            v = 1 - v
        f["z_" + col] = v.clip(0, 1)
    zcols = ["z_" + c for c in orient]
    f["rice_proxy_2026"] = f[zcols].mean(axis=1)
    return f, scales


def proxy_agreement(f):
    out = {}
    d = f.dropna(subset=["rice_proxy_2026", "rice_share_2023"])
    for scope, dd in [("pooled", d)] + [(s, d[d.site == s]) for s in SITES]:
        y = (dd.rice_share_2023 >= 0.5).astype(int)
        auc = None
        if 0 < y.sum() < len(y):
            from sklearn.metrics import roc_auc_score
            auc = float(roc_auc_score(y, dd.rice_proxy_2026))
        out[scope] = {
            "n_blocks": int(len(dd)),
            "spearman_proxy_vs_share2023": float(stats.spearmanr(
                dd.rice_proxy_2026, dd.rice_share_2023).statistic),
            "auc_vs_rice_dominant2023": auc,
            "mean_proxy_rice_dominant2023": float(
                dd.loc[dd.rice_share_2023 >= 0.5, "rice_proxy_2026"].mean()),
            "mean_proxy_low2023": float(
                dd.loc[dd.rice_share_2023 < 0.2, "rice_proxy_2026"].mean())}
    cal = d[d.site.isin(["S0", "S1"])]
    tst = d[~d.site.isin(["S0", "S1"])]
    for name, dd in (("calibration_S0_S1", cal), ("held_out_S2_S3_S4", tst)):
        y = (dd.rice_share_2023 >= 0.5).astype(int)
        from sklearn.metrics import roc_auc_score
        out[name] = {
            "n_blocks": int(len(dd)),
            "spearman": float(stats.spearmanr(
                dd.rice_proxy_2026, dd.rice_share_2023).statistic),
            "auc": float(roc_auc_score(y, dd.rice_proxy_2026))
            if 0 < y.sum() < len(y) else None}
    return out


# ============================================================ 3. benchmark tol
def build_panel_tol(site, sensor, tol, only_dates=None):
    opt = pd.read_csv(DERIVED / f"per_block_optical_{site}.csv")
    rad = pd.read_csv(DERIVED / (
        f"per_block_nisar_{site}.csv" if sensor == "nisar"
        else f"per_block_sentinel1_{site}.csv"))
    if only_dates is not None:
        rad = rad[rad["date"].isin(only_dates)].copy()
    pairs = p05.match_dates(rad["date"].unique(), opt["date"].unique(),
                            max_gap=tol)
    rad = rad[rad["date"].isin(pairs)].copy()
    rad["optical_date"] = rad["date"].map(pairs)
    return rad.merge(opt, left_on=["site", "block_id", "optical_date"],
                     right_on=["site", "block_id", "date"],
                     suffixes=("_radar", "_optical"))


def primary_panel_tol(site, tol):
    """05b.primary_panel replicated on a +/-tol-day matched NISAR panel."""
    panel = build_panel_tol(site, "nisar", tol)
    panel = p05b._fix_valid_frac(panel)
    track = p05b.PRIMARY_TRACK[site]
    panel = panel[panel["track"] == track].copy()
    cov = p05b.load_block_covariates(site)
    panel = panel.merge(cov, on="block_id", how="left")
    mask = np.load(DERIVED / f"common_mask_{site}_optical.npz")["common"]
    share = mask.reshape(40, 10, 40, 10).mean(axis=(1, 3)).ravel()
    panel["mask_share"] = panel["block_id"].map(dict(enumerate(share)))
    rel = panel["valid_frac"] / panel["mask_share"].clip(lower=1e-6)
    sup = panel.assign(ok=rel >= 0.8).groupby("block_id")["ok"].mean()
    panel["support_ok"] = panel["block_id"].map(sup >= 0.8)
    crop = set(cov.loc[cov.get("cropland", 0) >= 0.5, "block_id"])
    panel["crop_eligible"] = (panel["block_id"].isin(crop)
                              & panel["support_ok"].fillna(False)
                              & (panel["mask_share"] >= 0.5))
    prim = panel[panel["crop_eligible"] & (panel["valid_frac"] >= 0.5)]
    cnt = prim.groupby("block_id")["date_radar"].transform("count")
    return prim[cnt >= 4].copy()


def paired_tol(site, prim_nisar, geometry, tol):
    if geometry == "primary":
        s1 = build_panel_tol(site, "s1", tol,
                             p05c.s1_primary_geometry_dates(site))
    else:
        s1 = build_panel_tol(site, "s1", tol)
    s1 = p05b._fix_valid_frac(s1)
    cov = p05b.load_block_covariates(site)
    crop = set(cov.loc[cov.get("cropland", 0) >= 0.5, "block_id"])
    s1 = s1[s1["block_id"].isin(crop) & (s1["valid_frac"] >= 0.5)]
    a = prim_nisar[["block_id", "optical_date", "hv_db", "date_radar"]].rename(
        columns={"hv_db": "nisar_hv", "date_radar": "nisar_date"})
    b = s1[["block_id", "optical_date", "vh_db", "ndvi", "date_radar"]].rename(
        columns={"vh_db": "s1_vh", "date_radar": "s1_date"})
    m = a.merge(b, on=["block_id", "optical_date"], how="inner")
    if m.empty:
        return {"status": "no_common_block_dates"}, m
    rhos = {}
    for blk, g in m.groupby("block_id"):
        if len(g) >= 4:
            rn = stats.spearmanr(g["nisar_hv"], g["ndvi"]).statistic
            rc = stats.spearmanr(g["s1_vh"], g["ndvi"]).statistic
            if np.isfinite(rn) and np.isfinite(rc):
                rhos[blk] = (rn, rc)
    if len(rhos) < 10:
        return {"status": "too_few_paired_blocks", "n": len(rhos)}, m
    rdf = pd.DataFrame(rhos, index=["nisar", "s1"]).T
    dz = np.arctanh(rdf["nisar"].clip(-0.999, 0.999)) - np.arctanh(
        rdf["s1"].clip(-0.999, 0.999))
    rng = np.random.default_rng(11)
    rdf["sb"] = [(int(b) // 40) // 4 * 100 + (int(b) % 40) // 4
                 for b in rdf.index]
    dz_map = dict(zip(rdf.index, dz))
    boots = []
    for _ in range(1000):
        pick = rng.choice(rdf["sb"].unique(), size=rdf["sb"].nunique(),
                          replace=True)
        vals = [dz_map[b] for sb in pick
                for b in rdf.index[rdf["sb"] == sb]]
        if vals:
            boots.append(float(np.mean(vals)))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"status": "paired", "n_paired_blocks": int(len(rdf)),
            "n_paired_block_dates": int(len(m)),
            "nisar_hv_median_rho": float(rdf["nisar"].median()),
            "s1_vh_median_rho": float(rdf["s1"].median()),
            "paired_fisher_z_diff_mean": float(dz.mean()),
            "paired_fisher_z_diff_bootstrap_95ci": [float(lo), float(hi)]}, m


# ============================================================ main
def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    panels = get_primary_panels()
    rho_df = per_block_rvi_rhos(panels)
    out = {"label": LABEL, "tasks": {}}

    # ---- Task 1: proxy + D1 sensitivities + misclassification sim
    feats, scales = build_proxy()
    feats.to_csv(RESULTS / "revC_rice_proxy_2026_blocks.csv", index=False)
    rho_df = rho_df.merge(
        feats[["site", "block_id", "rice_proxy_2026"]],
        on=["site", "block_id"], how="left")
    agree = proxy_agreement(feats)
    d1_proxy = d1_from_rhos(rho_df, "rice_proxy_2026", 0.2, 0.5)
    d1_base = d1_from_rhos(rho_df, "rice_share_2023", 0.2, 0.5)
    d1_alt = {f"thr_{lo}_{hi}": d1_from_rhos(rho_df, "rice_share_2023", lo, hi)
              for lo, hi in ((0.3, 0.6), (0.1, 0.4))}
    # misclassification simulation: fraction p of blocks re-drawn toward
    # their site mean share (rotation/classification-error model), with
    # N(0, 0.05) jitter, clipped to [0,1]; 200 draws per p.
    sim = {}
    site_mean = rho_df.groupby("site")["rice_share_2023"].transform("mean")
    base_share = rho_df["rice_share_2023"].to_numpy(float)
    sm_arr = site_mean.to_numpy(float)
    for p in (0.10, 0.20, 0.30):
        contrasts, rd_rhos, lr_rhos = [], [], []
        rng = np.random.default_rng(400 + int(p * 100))
        for _ in range(200):
            redraw = rng.random(len(rho_df)) < p
            sh = base_share.copy()
            sh[redraw] = sm_arr[redraw]
            sh = np.clip(sh + rng.normal(0, 0.05, len(sh)), 0, 1)
            tmp = rho_df.assign(sh=sh)
            res = d1_from_rhos(tmp, "sh", 0.2, 0.5)
            if res["pooled_contrast_rice_minus_low"] is not None:
                contrasts.append(res["pooled_contrast_rice_minus_low"])
                rd_rhos.append(res["pooled"]["rice_dominant"]["random_effects_rho"])
                lr_rhos.append(res["pooled"]["low_rice"]["random_effects_rho"])
        sim[f"p_{p}"] = {
            "n_draws": len(contrasts),
            "contrast_median": float(np.median(contrasts)),
            "contrast_p2.5_97.5": [float(np.percentile(contrasts, 2.5)),
                                   float(np.percentile(contrasts, 97.5))],
            "frac_draws_contrast_negative": float(
                np.mean(np.array(contrasts) < 0)),
            "rice_dominant_rho_median": float(np.median(rd_rhos)),
            "low_rice_rho_median": float(np.median(lr_rhos))}
    out["tasks"]["crop_proxy_and_D1"] = {
        "label": LABEL,
        "proxy_rule": ("proxy = mean of five [0,1]-mapped features "
                       "(vh_min_early, vv_min_early oriented low=high; "
                       "vh_rise, ndvi_peak, ndvi_peak_doy oriented "
                       "high=high); mapping percentiles frozen on S0/S1 "
                       "calibration blocks (2023 rice-dominant or low) "
                       "and applied unchanged to all sites. NISAR is "
                       "excluded from features."),
        "proxy_scales_calibration_percentiles": scales,
        "agreement_with_2023_map": agree,
        "circularity_control": ("The proxy is built from Sentinel-1 and "
                                "Sentinel-2 series that also enter the "
                                "evaluation (S1 benchmark; NDVI is the "
                                "comparator). The proxy-stratified D1 is "
                                "therefore a consistency/sensitivity "
                                "analysis, NOT independent validation, "
                                "and the proxy is never called ground "
                                "truth."),
        "D1_frozen_2023_thr_0.2_0.5_recomputed": d1_base,
        "D1_proxy_thr_0.2_0.5": d1_proxy,
        "D1_alternative_thresholds_2023": d1_alt,
        "misclassification_simulation": {
            "model": ("Each draw: a fraction p of blocks has its 2023 "
                      "share replaced by its site-mean share (rotation "
                      "toward the local mean), plus N(0,0.05) jitter, "
                      "clipped to [0,1]. 200 draws per p."),
            "results": sim}}
    print("task1 done", json.dumps(agree), json.dumps(sim))

    # ---- Task 4a: pixel vs from-medians RVI, all sites
    rows4a = []
    for s, prim in panels.items():
        e = {"site": s}
        for col, lab in (("rvi_pixel_median", "pixel_median"),
                         ("rvi_from_medians", "from_medians"),
                         ("rvi", "frozen_panel_rvi")):
            rdf = p05.per_block_rho(prim, col, min_dates=4)
            e[lab] = fs(rdf["rho"], rdf["n_dates"]) if not rdf.empty else {}
        e["delta_RE_pixel_minus_frommedians"] = float(
            e["pixel_median"]["random_effects_rho"]
            - e["from_medians"]["random_effects_rho"])
        rows4a.append(e)
    pd.DataFrame(rows4a).to_csv(
        RESULTS / "revC_pixel_vs_aggregated_rvi.csv", index=False)

    # ---- Task 4b: cropland eligibility thresholds 40/60
    elig = {}
    for thr in (0.40, 0.60):
        per_site, concat_rhos = {}, []
        for s in SITES:
            panel = build_panel_tol(s, "nisar", 4)
            panel = p05b._fix_valid_frac(panel)
            panel = panel[panel["track"] == p05b.PRIMARY_TRACK[s]].copy()
            cov = p05b.load_block_covariates(s)
            panel = panel.merge(cov, on="block_id", how="left")
            mask = np.load(DERIVED / f"common_mask_{s}_optical.npz")["common"]
            sh = mask.reshape(40, 10, 40, 10).mean(axis=(1, 3)).ravel()
            panel["mask_share"] = panel["block_id"].map(dict(enumerate(sh)))
            rel = panel["valid_frac"] / panel["mask_share"].clip(lower=1e-6)
            sup = panel.assign(ok=rel >= 0.8).groupby("block_id")["ok"].mean()
            panel["support_ok"] = panel["block_id"].map(sup >= 0.8)
            crop = set(cov.loc[cov.get("cropland", 0) >= thr, "block_id"])
            panel["crop_eligible"] = (
                panel["block_id"].isin(crop)
                & panel["support_ok"].fillna(False)
                & (panel["mask_share"] >= 0.5))
            prim = panel[panel["crop_eligible"]
                         & (panel["valid_frac"] >= 0.5)]
            cnt = prim.groupby("block_id")["date_radar"].transform("count")
            prim = prim[cnt >= 4].copy()
            rdf = p05.per_block_rho(prim, "rvi", min_dates=4)
            per_site[s] = {"n_blocks_panel": int(prim.block_id.nunique()),
                           "E1_rvi": fs(rdf["rho"], rdf["n_dates"])}
            rr = rdf.copy()
            rr["site"] = s
            rr = rr.merge(prim.groupby("block_id").first().reset_index()
                          [["block_id", "rice_share_2023"]],
                          on="block_id", how="left")
            concat_rhos.append(rr)
        elig[f"thr_{thr}"] = {
            "per_site": per_site,
            "pooled_D1": d1_from_rhos(pd.concat(concat_rhos),
                                      "rice_share_2023", 0.2, 0.5)}
    print("task4ab done")

    # ---- Task 4c/4d: retained vs excluded; WC static-mask note
    mask_rows, wc_note = [], {}
    wc = pd.read_csv(DERIVED / "worldcover_shares.csv", comment="#")
    wcp = wc.pivot_table(index=["site", "block"], columns="class_name",
                         values="share", aggfunc="first").fillna(0)
    for s in SITES:
        retained = set(panels[s]["block_id"].unique())
        allb = set(range(1600))
        excl = allb - retained
        rice = pd.read_csv(DERIVED / "crop_shares_rice2023.csv", comment="#")
        rmap = dict(zip(rice[rice.site == s]["block"],
                        rice[rice.site == s]["rice_share_2023"]))
        def mean_share(blocks, col=None, mapping=None):
            if mapping is not None:
                v = [mapping.get(b, 0.0) for b in blocks]
            else:
                v = [wcp.loc[(s, b), col] if (s, b) in wcp.index else 0.0
                     for b in blocks]
            return float(np.mean(v)) if v else None
        row = {"site": s, "n_retained": len(retained),
               "n_excluded": len(excl),
               "rice_share_retained_mean": mean_share(retained, mapping=rmap),
               "rice_share_excluded_mean": mean_share(excl, mapping=rmap)}
        for col in ("cropland", "built_up", "water", "tree_cover",
                    "grassland"):
            row[f"{col}_retained"] = mean_share(retained, col=col)
            row[f"{col}_excluded"] = mean_share(excl, col=col)
        mask_rows.append(row)
        pb = panels[s]["block_id"].unique()
        sub = wcp.loc[s].reindex(pb).fillna(0)
        wc_note[s] = {
            "n_panel_blocks": int(len(pb)),
            "frac_blocks_builtup_ge10pct": float((sub.get("built_up", 0) >= 0.10).mean()),
            "frac_blocks_water_ge10pct": float((sub.get("water", 0) >= 0.10).mean()),
            "frac_blocks_builtup_or_water_ge10pct": float(
                ((sub.get("built_up", 0) + sub.get("water", 0)) >= 0.10).mean()),
            "frac_blocks_builtup_ge25pct": float((sub.get("built_up", 0) >= 0.25).mean())}
    pd.DataFrame(mask_rows).to_csv(
        RESULTS / "revC_retained_vs_excluded.csv", index=False)
    out["tasks"]["resolution_masks"] = {
        "label": LABEL, "pixel_vs_aggregated": rows4a,
        "eligibility_thresholds": elig,
        "retained_vs_excluded": mask_rows,
        "worldcover_static_mask_note": wc_note}
    print("task4cd done")

    # ---- Task 3: benchmark tolerance sensitivity
    bench_rows, gap_rows = [], []
    for tol in (2, 4, 7):
        for s in SITES:
            prim = primary_panel_tol(s, tol)
            for geo in ("primary", "all"):
                res, m = paired_tol(s, prim, geo, tol)
                bench_rows.append({"site": s, "geometry": geo,
                                   "tolerance_days": tol, **res})
                if tol in (4,) and not m.empty and "nisar_date" in m:
                    dd = (pd.to_datetime(m["nisar_date"])
                          - pd.to_datetime(m["s1_date"])).dt.days
                    gap_rows.append({
                        "site": s, "geometry": geo,
                        "n_paired_block_dates": int(len(m)),
                        "nisar_minus_s1_days_median": float(dd.median()),
                        "nisar_minus_s1_days_mean": float(dd.mean()),
                        "abs_diff_days_median": float(dd.abs().median()),
                        "abs_diff_days_p90": float(dd.abs().quantile(0.9)),
                        "abs_diff_days_max": int(dd.abs().max()),
                        "frac_same_day": float((dd == 0).mean()),
                        "frac_abs_le2": float((dd.abs() <= 2).mean()),
                        "frac_abs_le4": float((dd.abs() <= 4).mean()),
                        "frac_abs_le7": float((dd.abs() <= 7).mean())})
    pd.DataFrame(bench_rows).to_csv(
        RESULTS / "revC_benchmark_tolerance.csv", index=False)
    pd.DataFrame(gap_rows).to_csv(
        RESULTS / "revC_nisar_s1_time_gaps.csv", index=False)
    out["tasks"]["benchmark_tolerance"] = {
        "label": LABEL,
        "method": ("Panels rebuilt from retained per-block series at "
                   "each optical-matching tolerance (05 match_dates with "
                   "max_gap = tol) for BOTH the NISAR primary panel and "
                   "the Sentinel-1 series; paired benchmark machinery "
                   "identical to 05c (crop blocks, >=4 paired dates, "
                   "super-block bootstrap, seed 11). All tolerances "
                   "reported; none selected."),
        "rows": bench_rows, "nisar_s1_time_gaps_tol4": gap_rows}
    print("task3 done")

    # ---- Task 2b: subregion trajectories (S3 west/east; S4 north/south)
    sub = {}
    for s, rule in (("S3", "west_east_longitude"),
                    ("S4", "north_south_latitude")):
        prim = panels[s].copy()
        prim["row"] = prim["block_id"] // 40
        prim["col"] = prim["block_id"] % 40
        if s == "S3":
            prim["subregion"] = np.where(
                prim["col"] < 20, "west_reclaimed_fringe_side",
                "east_old_alluvial_side")
        else:
            prim["subregion"] = np.where(
                prim["row"] < 20, "north_quesna_side", "south_shibin_side")
        entry = {"rule": ("S3: block column <20 (western half of the "
                          "20 km window) = reclaimed-fringe side; >=20 = "
                          "old-alluvial side (Damanhur NE). Crude "
                          "geographic proxy for the Nubaria reclamation "
                          "gradient described in SITES_AND_DESIGN S3."
                          if s == "S3" else
                          "S4: block row <20 (northern half) = Quesna "
                          "side; >=20 = Shibin El Kom side. Geographic "
                          "split only; no environmental layer retained "
                          "in the repo separates S4 subregions.")}
        for name, g in prim.groupby("subregion"):
            traj = g.groupby("date_radar")[["hh_db", "hv_db", "rvi"]].median()
            rdf = p05.per_block_rho(g, "rvi", min_dates=4)
            entry[name] = {
                "n_blocks": int(g.block_id.nunique()),
                "mean_rice_share_2023": float(g.groupby("block_id")
                                              ["rice_share_2023"].first().mean()),
                "E1_rvi": fs(rdf["rho"], rdf["n_dates"]),
                "trajectory_median": {str(k): {c: float(v) for c, v in r.items()}
                                      for k, r in traj.iterrows()}}
        sub[s] = entry
    # S4 rice-dominant blocks characterisation
    s4 = panels["S4"].copy()
    first = s4.groupby("block_id").first().reset_index()
    rd = first[first.rice_share_2023 >= 0.5]
    rest = first[first.rice_share_2023 < 0.5]
    wc_cols = [c for c in first.columns if c in (
        "cropland", "built_up", "water", "tree_cover", "grassland",
        "shrubland", "bare_sparse", "herbaceous_wetland")]
    s4_char = {
        "n_rice_dominant_blocks": int(len(rd)),
        "centroid_row_col": [float((rd.block_id // 40).mean()),
                             float((rd.block_id % 40).mean())],
        "centroid_row_col_rest": [float((rest.block_id // 40).mean()),
                                  float((rest.block_id % 40).mean())],
        "row_range": [int((rd.block_id // 40).min()),
                      int((rd.block_id // 40).max())],
        "col_range": [int((rd.block_id % 40).min()),
                      int((rd.block_id % 40).max())],
        "worldcover_means_rice_dominant": {
            c: float(rd[c].mean()) for c in wc_cols},
        "worldcover_means_rest": {c: float(rest[c].mean()) for c in wc_cols},
        "note": ("Block row 0 = northern edge of window, col 0 = western "
                 "edge (block_id = row*40+col on the north-up UTM grid).")}
    out["tasks"]["subregions"] = {"label": LABEL, "S3_S4": sub,
                                  "S4_rice_dominant_characterisation": s4_char}
    print("task2b done")

    with open(RESULTS / "revC_summary.json", "w") as fh:
        json.dump(out, fh, indent=1, default=str)
    print("WROTE revC_summary.json")


if __name__ == "__main__":
    main()
