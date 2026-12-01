"""Work Package B (POST HOC sensitivities) — Revision 2026-12-01, §§5,6,7,9.

NEW file only; never writes frozen results. All outputs carry the
revB_ prefix and are labelled POST HOC. Associational language only.

Tasks:
 1. Dependence: Moran's I + semivariogram of per-block E1 rho fields;
    super-block bootstrap sensitivity (1/2/4 km); leave-one-date-out;
    ESS table; Fisher-z handling counts.
 2. Meta-analysis: DL (validation vs frozen) / REML / Paule-Mandel,
    normal + Hartung-Knapp CIs, prediction intervals.
 3. Rice gradient continuous: Fisher-z(RVI rho) ~ rice + rice^2 + site FE,
    2 km super-block bootstrap; within/between (Mundlak) decomposition;
    LOSO; equal-site-weight vs block-weight; composition check.
 4. Covariate ladder for D2 MixedLM with sequential adjustment,
    VIF diagnostics, and a bootstrap-convergence run for the full-model
    HH attenuation.

Block geometry (src/common.py, confirmed): 40x40 grid of 500 m blocks,
block_id = row*40 + col, row = block_id//40, col = block_id%40.
"""
from __future__ import annotations

import json
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "panel05b", Path(__file__).resolve().parent / "05b_panel_audit.py")
p05b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p05b)
p05 = p05b.p05

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results" / "tables"
SITES = ["S0", "S1", "S2", "S3", "S4"]
VARS = ["hv_db", "hh_db", "rvi"]
POSTHOC = "POST HOC sensitivity (not in frozen Analysis Plan v2.0)"
RNG_SEED = 20261130  # frozen-plan seed discipline (05_panel_analysis.py)
T0 = time.time()


def log(msg):
    print(f"[{time.time()-T0:7.1f}s] {msg}", flush=True)


# ------------------------------------------------------------------ panels
def load_panels() -> dict[str, pd.DataFrame]:
    panels = {}
    for site in SITES:
        prim, flow = p05b.primary_panel(site, "nisar")
        era5 = p05b.load_era5(site)
        t2m_map = dict(zip(era5["date"], era5["t2m_mean_c"]))
        prim = prim.copy()
        prim["t2m"] = pd.to_datetime(prim["date_radar"]).map(t2m_map)
        prim["doy"] = pd.to_datetime(prim["date_radar"]).dt.dayofyear
        panels[site] = prim
        log(f"panel {site}: {prim['block_id'].nunique()} blocks, "
            f"{prim['date_radar'].nunique()} dates, {len(prim)} rows")
    return panels


def fast_per_block_rho(panel: pd.DataFrame, xcol: str,
                       min_dates: int = 4) -> pd.DataFrame:
    """Per-block Spearman rho via grouped ranks (equivalent to
    p05.per_block_rho / scipy spearmanr with average ties; constant
    series -> NaN, matching p05.spearman's ptp==0 rule)."""
    d = panel[["block_id", xcol, "ndvi"]].dropna()
    d = d.groupby("block_id").filter(lambda g: len(g) >= min_dates)
    if d.empty:
        return pd.DataFrame(columns=["block_id", "n_dates", "rho"])
    rx = d.groupby("block_id")[xcol].rank()
    ry = d.groupby("block_id")["ndvi"].rank()
    dd = pd.DataFrame({"b": d["block_id"].to_numpy(), "rx": rx.to_numpy(),
                       "ry": ry.to_numpy()})
    g = dd.groupby("b")
    n = g.size()
    mx, my = g["rx"].transform("mean"), g["ry"].transform("mean")
    dd["cx"], dd["cy"] = dd["rx"] - mx, dd["ry"] - my
    dd["sxy"] = dd["cx"] * dd["cy"]
    dd["sxx"] = dd["cx"] ** 2
    dd["syy"] = dd["cy"] ** 2
    agg = dd.groupby("b")[["sxy", "sxx", "syy"]].sum()
    rho = agg["sxy"] / np.sqrt(agg["sxx"] * agg["syy"])
    rho[(agg["sxx"] <= 0) | (agg["syy"] <= 0)] = np.nan
    return pd.DataFrame({"block_id": agg.index, "n_dates": n,
                         "rho": rho}).reset_index(drop=True)


# ---------------------------------------------------------------- task 1a
def morans_i(values: np.ndarray, bids: np.ndarray, n_perm: int = 999,
             seed: int = RNG_SEED) -> dict:
    """Rook-adjacency Moran's I on the 40x40 grid + permutation p."""
    grid = np.full(1600, np.nan)
    grid[bids] = values
    grid = grid.reshape(40, 40)
    mask = np.isfinite(grid)
    z = np.where(mask, grid - np.nanmean(grid), 0.0)
    # rook neighbour sums via shifts
    nb_sum = np.zeros_like(z)
    nb_cnt = np.zeros_like(z)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        zs = np.roll(np.roll(z, dz, 0), dx, 1)
        ms = np.roll(np.roll(mask, dz, 0), dx, 1)
        if dz == 1:
            zs[0, :], ms[0, :] = 0, False
        if dz == -1:
            zs[-1, :], ms[-1, :] = 0, False
        if dx == 1:
            zs[:, 0], ms[:, 0] = 0, False
        if dx == -1:
            zs[:, -1], ms[:, -1] = 0, False
        nb_sum += np.where(ms, zs, 0.0)
        nb_cnt += ms
    n = int(mask.sum())
    W = float(nb_cnt[mask].sum())
    num = float((z[mask] * nb_sum[mask]).sum())
    den = float((z[mask] ** 2).sum())
    I = (n / W) * (num / den) if den > 0 and W > 0 else np.nan
    rng = np.random.default_rng(seed)
    flat = grid[mask]
    ge = 0
    for _ in range(n_perm):
        perm = rng.permutation(flat)
        gp = np.full(1600, np.nan)
        # place permuted values back on the same masked cells
        idx = np.where(mask.ravel())[0]
        gp[idx] = perm
        gp = gp.reshape(40, 40)
        zp = np.where(mask, gp - perm.mean(), 0.0)
        ns = np.zeros_like(zp)
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            zs = np.roll(np.roll(zp, dz, 0), dx, 1)
            ms = np.roll(np.roll(mask, dz, 0), dx, 1)
            if dz == 1:
                zs[0, :], ms[0, :] = 0, False
            if dz == -1:
                zs[-1, :], ms[-1, :] = 0, False
            if dx == 1:
                zs[:, 0], ms[:, 0] = 0, False
            if dx == -1:
                zs[:, -1], ms[:, -1] = 0, False
            ns += np.where(ms, zs, 0.0)
        Ip = (n / W) * float((zp[mask] * ns[mask]).sum()) / \
            float((zp[mask] ** 2).sum())
        ge += Ip >= I
    return {"morans_I": float(I), "expected_I_null": -1.0 / (n - 1),
            "perm_p_two_sided_approx": float((ge + 1) / (n_perm + 1)),
            "n_blocks": n, "n_perm": n_perm}


def semivariogram(values: np.ndarray, bids: np.ndarray,
                  seed: int = RNG_SEED) -> list[dict]:
    """Empirical semivariogram of the rho field from sampled pairs."""
    rng = np.random.default_rng(seed)
    r = bids // 40 * 0.5
    c = bids % 40 * 0.5
    n = len(values)
    i = rng.integers(0, n, 300_000)
    j = rng.integers(0, n, 300_000)
    keep = i != j
    i, j = i[keep], j[keep]
    dist = np.hypot(r[i] - r[j], c[i] - c[j])
    gam = 0.5 * (values[i] - values[j]) ** 2
    var = float(np.var(values))
    bins = [(0.0, 0.75), (0.75, 1.25), (1.25, 1.75), (1.75, 2.5),
            (2.5, 3.5), (3.5, 4.5), (4.5, 6.0), (6.0, 8.0), (8.0, 10.5)]
    out = []
    for lo, hi in bins:
        m = (dist >= lo) & (dist < hi)
        if m.sum() > 100:
            g = float(gam[m].mean())
            out.append({"lag_lo_km": lo, "lag_hi_km": hi,
                        "lag_mid_km": float(dist[m].mean()),
                        "semivariance": g, "n_pairs": int(m.sum()),
                        "implied_correlation": 1.0 - g / var if var else None})
    return out


# ------------------------------------------------- task 1b: sb bootstrap
def sb_median_ci(rhos: np.ndarray, bids: np.ndarray, sb_blocks: int,
                 reps: int = 2000, seed: int = RNG_SEED) -> tuple:
    """Median-rho CI resampling super-blocks of sb_blocks x sb_blocks
    blocks (sb_blocks=2 -> 1 km, 4 -> 2 km, 8 -> 4 km). Value-count
    acceleration: Spearman rho from 9-10 dates takes few distinct
    values, so medians come from cumulative counts."""
    sb = (bids // 40 // sb_blocks) * 100 + (bids % 40 // sb_blocks)
    uniq_sb, inv = np.unique(sb, return_inverse=True)
    vals, counts0 = np.unique(rhos, return_counts=True)
    mat = np.zeros((len(uniq_sb), len(vals)), dtype=np.int64)
    np.add.at(mat, (inv, np.searchsorted(vals, rhos)), 1)
    rng = np.random.default_rng(seed)
    meds = np.empty(reps)
    for k in range(reps):
        pick = rng.integers(0, len(uniq_sb), len(uniq_sb))
        cnt = mat[pick].sum(axis=0)
        cum = np.cumsum(cnt)
        tot = cum[-1]
        med_lo = vals[np.searchsorted(cum, (tot - 1) // 2)]
        med_hi = vals[np.searchsorted(cum, tot // 2)]
        meds[k] = 0.5 * (med_lo + med_hi) if tot % 2 == 0 else med_hi
    lo, hi = np.percentile(meds, [2.5, 97.5])
    return float(lo), float(hi), float(hi - lo)


# ---------------------------------------------------------------- task 2
def meta_all(y: np.ndarray, v: np.ndarray) -> dict:
    """DL / REML / Paule-Mandel random-effects meta-analysis on z scale,
    each with normal CI, Hartung-Knapp CI and a 95% prediction interval."""
    from scipy.optimize import brentq, minimize_scalar
    k = len(y)
    w = 1.0 / v
    mu_f = float(np.sum(w * y) / np.sum(w))
    Q = float(np.sum(w * (y - mu_f) ** 2))
    denom = np.sum(w) - np.sum(w ** 2) / np.sum(w)
    tau2_dl = max(0.0, (Q - (k - 1)) / denom) if denom > 0 else 0.0

    def reml_nll(t2):
        wr = 1.0 / (v + t2)
        mu = np.sum(wr * y) / np.sum(wr)
        return 0.5 * (np.sum(np.log(v + t2)) + np.log(np.sum(wr))
                      + np.sum(wr * (y - mu) ** 2))
    res = minimize_scalar(reml_nll, bounds=(0, 10), method="bounded")
    tau2_reml = float(res.x) if res.fun < reml_nll(0) else 0.0

    def pm_eq(t2):
        wr = 1.0 / (v + t2)
        mu = np.sum(wr * y) / np.sum(wr)
        return float(np.sum(wr * (y - mu) ** 2) - (k - 1))
    if pm_eq(0.0) <= 0:
        tau2_pm = 0.0
    else:
        try:
            tau2_pm = float(brentq(pm_eq, 0, 100))
        except ValueError:
            tau2_pm = tau2_dl

    out = {}
    t_hk = stats.t.ppf(0.975, k - 1)
    t_pi = stats.t.ppf(0.975, k - 2) if k > 2 else np.nan
    for name, t2 in (("DL", tau2_dl), ("REML", tau2_reml),
                     ("PM", tau2_pm)):
        wr = 1.0 / (v + t2)
        mu = float(np.sum(wr * y) / np.sum(wr))
        se = float(np.sqrt(1.0 / np.sum(wr)))
        q_hk = float(np.sum(wr * (y - mu) ** 2) / (k - 1))
        se_hk = float(np.sqrt(q_hk / np.sum(wr)))
        pi_sd = float(np.sqrt(t2 + se ** 2))
        out[name] = {
            "tau2": float(t2), "mu_z": mu, "se_z": se,
            "pooled_rho": float(np.tanh(mu)),
            "ci_normal_rho": [float(np.tanh(mu - 1.96 * se)),
                              float(np.tanh(mu + 1.96 * se))],
            "ci_hk_rho": [float(np.tanh(mu - t_hk * se_hk)),
                          float(np.tanh(mu + t_hk * se_hk))],
            "hk_scale_q": q_hk,
            "pi_rho": ([float(np.tanh(mu - t_pi * pi_sd)),
                        float(np.tanh(mu + t_pi * pi_sd))]
                       if k > 2 else None)}
    out["Q"] = Q
    out["I2"] = max(0.0, (Q - (k - 1)) / Q) if Q > 0 else 0.0
    return out


# ---------------------------------------------------------------- task 4
def fit_mixedlm_spec(df: pd.DataFrame, terms: list[str],
                     pooled: bool = False):
    import statsmodels.formula.api as smf
    rhs = "hv_db + hh_db" + "".join(f" + {t}" for t in terms)
    if pooled:
        rhs += " + C(site)"
    cols = ["ndvi", "hv_db", "hh_db"] + \
        [t.split(":")[0] for t in terms] + \
        ([t.split(":")[1] for t in terms if ":" in t])
    cols = list(dict.fromkeys(cols))
    if pooled:
        cols += ["site"]
    d = df[cols + ["block_key"]].dropna()
    if len(d) < 100 or d["block_key"].nunique() < 20:
        return None, d
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = smf.mixedlm(f"ndvi ~ {rhs}", d,
                            groups=d["block_key"]).fit(reml=False)
        return m, d
    except Exception:  # noqa: BLE001
        return None, d


LADDER = [
    ("M0_unadjusted", []),
    ("M1_plus_SMAP", ["sm"]),
    ("M2_plus_weather", ["sm", "precip12", "t2m"]),
    ("M3_plus_rice", ["sm", "precip12", "t2m", "rice_share_2023"]),
    ("M4_plus_HVxrice", ["sm", "precip12", "t2m", "rice_share_2023",
                         "hv_db:rice_share_2023"]),
]
FROZEN_TERMS = ["sm", "precip12", "rice_share_2023",
                "hv_db:rice_share_2023"]  # 05b fit_mixedlm(adjusted=True)


def main():
    panels = load_panels()
    results: dict = {"label": POSTHOC, "seed": RNG_SEED}

    # ---------- per-block rhos (validate vs frozen fisher summaries)
    rhos: dict[str, dict[str, pd.DataFrame]] = {}
    handling_rows = []
    for site in SITES:
        rhos[site] = {}
        audit = json.loads((RESULTS / f"panel_audit_{site}.json").read_text())
        n_panel = int(panels[site]["block_id"].nunique())
        for var in VARS:
            rdf = fast_per_block_rho(panels[site], var)
            rhos[site][var] = rdf
            fs = p05b.fisher_summary(rdf["rho"], rdf["n_dates"])
            ref = audit[f"E1_{var}"]
            n_nan = int(rdf["rho"].isna().sum())
            n_extreme = int((rdf["rho"].abs() >= 0.999).sum())
            handling_rows.append({
                "site": site, "variable": var, "panel_blocks": n_panel,
                "blocks_with_ge4_dates": int(len(rdf)),
                "rho_nan_constant_or_incomplete": n_nan,
                "rho_abs_ge_0.999_excluded_by_fisher": n_extreme,
                "blocks_in_fisher_summary": fs.get("n_blocks"),
                "frozen_n_blocks": ref.get("n_blocks"),
                "recomputed_RE_rho": fs.get("random_effects_rho"),
                "frozen_RE_rho": ref.get("random_effects_rho"),
                "abs_diff_RE_rho": (abs(fs["random_effects_rho"]
                                        - ref["random_effects_rho"])
                                    if fs.get("random_effects_rho")
                                    is not None else None)})
            log(f"rho {site} {var}: n={len(rdf)} nan={n_nan} "
                f"diff_vs_frozen={handling_rows[-1]['abs_diff_RE_rho']}")
    pd.DataFrame(handling_rows).to_csv(
        RESULTS / "revB_fisher_handling.csv", index=False)
    results["fisher_handling"] = handling_rows

    # ---------- 1a Moran + variogram
    moran_rows, vario = [], {}
    for site in SITES:
        vario[site] = {}
        for var in VARS:
            rdf = rhos[site][var].dropna(subset=["rho"])
            mi = morans_i(rdf["rho"].to_numpy(),
                          rdf["block_id"].to_numpy())
            moran_rows.append({"site": site, "variable": var, **mi})
            vario[site][var] = semivariogram(
                rdf["rho"].to_numpy(), rdf["block_id"].to_numpy())
            log(f"Moran {site} {var}: I={mi['morans_I']:.3f} "
                f"p={mi['perm_p_two_sided_approx']:.4f}")
    pd.DataFrame(moran_rows).to_csv(RESULTS / "revB_morans_i.csv",
                                    index=False)
    results["morans_i"] = moran_rows
    results["semivariogram"] = vario

    # ---------- 1b super-block bootstrap sensitivity
    sb_rows = []
    for site in SITES:
        for var in VARS:
            rdf = rhos[site][var].dropna(subset=["rho"])
            for km, sbb in ((1, 2), (2, 4), (4, 8)):
                lo, hi, width = sb_median_ci(
                    rdf["rho"].to_numpy(), rdf["block_id"].to_numpy(), sbb)
                sb_rows.append({"site": site, "variable": var,
                                "superblock_km": km, "ci_lo": lo,
                                "ci_hi": hi, "ci_width": width,
                                "median_rho": float(rdf["rho"].median()),
                                "replicates": 2000, "seed": RNG_SEED})
            log(f"SB {site} {var} done")
    pd.DataFrame(sb_rows).to_csv(RESULTS / "revB_superblock_sens.csv",
                                 index=False)
    results["superblock_sensitivity"] = sb_rows

    # ---------- 1c leave-one-date-out
    lodo_rows = []
    for site in SITES:
        panel = panels[site]
        dates = sorted(panel["date_radar"].unique())
        for var in VARS:
            base = p05b.fisher_summary(rhos[site][var]["rho"],
                                       rhos[site][var]["n_dates"])
            base_re = base["random_effects_rho"]
            worst = (None, 0.0)
            per_date = {}
            for d in dates:
                sub = panel[panel["date_radar"] != d]
                rdf = fast_per_block_rho(sub, var)
                fs = p05b.fisher_summary(rdf["rho"], rdf["n_dates"])
                delta = fs["random_effects_rho"] - base_re
                per_date[str(d)] = {"RE_rho": fs["random_effects_rho"],
                                    "delta": float(delta)}
                if abs(delta) > abs(worst[1]):
                    worst = (str(d), float(delta))
            lodo_rows.append({"site": site, "variable": var,
                              "base_RE_rho": base_re,
                              "max_abs_delta": abs(worst[1]),
                              "influential_date": worst[0],
                              "delta_at_max": worst[1],
                              "flag_gt_0.05": bool(abs(worst[1]) > 0.05),
                              "per_date": per_date})
            log(f"LODO {site} {var}: max|d|={abs(worst[1]):.4f} "
                f"({worst[0]})")
    pd.DataFrame([{k: v for k, v in r.items() if k != "per_date"}
                  for r in lodo_rows]).to_csv(
        RESULTS / "revB_lodo.csv", index=False)
    results["leave_one_date_out"] = lodo_rows

    # ---------- 1d ESS table
    ess_rows = []
    moran_map = {(r["site"], r["variable"]): r["morans_I"]
                 for r in moran_rows}
    for site in SITES:
        audit = json.loads((RESULTS / f"panel_audit_{site}.json").read_text())
        ess = audit["ESS_ndvi"]
        flow = audit["analysis_set_flow"]
        for var in VARS:
            I = moran_map[(site, var)]
            n_blocks = int(rhos[site][var]["rho"].notna().sum())
            spat_eff = n_blocks * (1 - I) / (1 + I) if I > -1 else np.nan
            ess_rows.append({
                "site": site, "variable": var,
                "nominal_block_dates": flow["block_dates_primary"],
                "n_blocks": n_blocks,
                "mean_T_eff_per_block": ess["mean_T_eff_per_block"],
                "temporal_ESS_blocks_x_Teff": float(
                    n_blocks * ess["mean_T_eff_per_block"]),
                "morans_I_rho_field": I,
                "spatial_eff_blocks_moran_adj": float(spat_eff),
                "combined_ESS_spatial_x_temporal": float(
                    spat_eff * ess["mean_T_eff_per_block"]),
                "spatial_formula": "n_eff = n (1-I)/(1+I)"})
    pd.DataFrame(ess_rows).to_csv(RESULTS / "revB_ess.csv", index=False)
    results["ess"] = ess_rows

    # ---------- 2 meta-analysis
    pooled_frozen = json.loads((RESULTS / "pooled_panel.json").read_text())
    meta_out = {}
    meta_rows = []
    for family, key in (("E1", "pooled_E1_meta"),
                        ("E1_double_anomaly",
                         "pooled_E1_double_anomaly_meta")):
        meta_out[family] = {}
        for var in VARS:
            blk = pooled_frozen[key][var]
            est = blk["per_site_z"]
            y = np.array([est[s][0] for s in SITES])
            v = np.array([est[s][1] for s in SITES]) ** 2
            m = meta_all(y, v)
            m["frozen_DL_pooled_rho"] = blk["pooled_rho"]
            m["frozen_DL_ci"] = blk["pooled_95ci"]
            m["DL_reproduction_abs_diff"] = abs(
                m["DL"]["pooled_rho"] - blk["pooled_rho"])
            meta_out[family][var] = m
            for est_name in ("DL", "REML", "PM"):
                e = m[est_name]
                meta_rows.append({
                    "family": family, "variable": var,
                    "estimator": est_name, "tau2": e["tau2"],
                    "pooled_rho": e["pooled_rho"],
                    "ci_lo": e["ci_normal_rho"][0],
                    "ci_hi": e["ci_normal_rho"][1],
                    "hk_lo": e["ci_hk_rho"][0], "hk_hi": e["ci_hk_rho"][1],
                    "pi_lo": e["pi_rho"][0] if e["pi_rho"] else None,
                    "pi_hi": e["pi_rho"][1] if e["pi_rho"] else None})
            log(f"meta {family} {var}: DL diff="
                f"{m['DL_reproduction_abs_diff']:.2e}")
    pd.DataFrame(meta_rows).to_csv(RESULTS / "revB_meta_estimators.csv",
                                   index=False)
    results["meta_analysis"] = meta_out

    # ---------- 3 rice gradient (continuous)
    grad_frames = []
    for site in SITES:
        rdf = rhos[site]["rvi"][["block_id", "rho", "n_dates"]].copy()
        rdf["site"] = site
        cov = panels[site][["block_id", "rice_share_2023"]] \
            .drop_duplicates("block_id")
        rdf = rdf.merge(cov, on="block_id", how="left")
        grad_frames.append(rdf)
    grad = pd.concat(grad_frames).dropna(subset=["rho"])
    grad = grad[grad["rho"].abs() < 0.999].copy()
    grad["z"] = np.arctanh(grad["rho"])
    grad["rice"] = grad["rice_share_2023"]
    grad["sb"] = [(b // 40) // 4 * 100 + (b % 40) // 4
                  for b in grad["block_id"]]
    grad["sb_key"] = grad["site"] + ":" + grad["sb"].astype(str)
    log(f"gradient blocks: {len(grad)}")

    def design(df, kind, sites=None):
        if kind == "fe_quad":
            present = sites or sorted(df["site"].unique())
            X = [df["rice"], df["rice"] ** 2]
            cols = ["rice", "rice2"]
            for s in present:
                X.append((df["site"] == s).astype(float).to_numpy())
                cols.append(f"FE_{s}")
            return np.column_stack(X), cols
        if kind == "mundlak":
            sm = df.groupby("site")["rice"].transform("mean")
            X = np.column_stack([np.ones(len(df)),
                                 (df["rice"] - sm).to_numpy(),
                                 sm.to_numpy()])
            return X, ["const", "rice_within", "rice_between"]
        raise ValueError(kind)

    def fit_grad(df, kind, weights=None):
        X, cols = design(df, kind)
        w = np.ones(len(df)) if weights is None else weights
        XtW = X.T * w
        beta = np.linalg.solve(XtW @ X, XtW @ df["z"].to_numpy())
        return dict(zip(cols, beta)), X, cols

    def predict_fe(beta, rice_val, sites=None):
        # site-FE model: average prediction over sites (equal site share)
        sites = sites or [s for s in SITES if f"FE_{s}" in beta]
        base = beta["rice"] * rice_val + beta["rice2"] * rice_val ** 2
        fe_mean = np.mean([beta[f"FE_{s}"] for s in sites])
        return float(np.tanh(base + fe_mean))

    beta_fe, _, _ = fit_grad(grad, "fe_quad")
    fitted = {rv: predict_fe(beta_fe, rv)
              for rv in (0.0, 0.25, 0.5, 0.75, 1.0)}
    # 2 km super-block bootstrap (500 reps) for fitted values + coefs
    rng = np.random.default_rng(RNG_SEED)
    sb_groups = {k: g for k, g in grad.groupby("sb_key")}
    sb_keys = list(sb_groups)
    # precompute per-superblock sufficient statistics for fe_quad design
    def ss_stats(df):
        X, cols = design(df, "fe_quad", sites=SITES)
        return X.T @ X, X.T @ df["z"].to_numpy(), cols
    per_sb = {k: ss_stats(g) for k, g in sb_groups.items()}
    boot_fitted = {rv: [] for rv in fitted}
    boot_beta = []
    for _ in range(500):
        pick = rng.choice(sb_keys, size=len(sb_keys), replace=True)
        XtX = sum(per_sb[k][0] for k in pick)
        Xty = sum(per_sb[k][1] for k in pick)
        try:
            b = np.linalg.solve(XtX, Xty)
        except np.linalg.LinAlgError:
            continue
        bd = dict(zip(per_sb[sb_keys[0]][2], b))
        boot_beta.append(bd)
        for rv in fitted:
            boot_fitted[rv].append(predict_fe(bd, rv))
    fitted_ci = {str(rv): [float(np.percentile(v, 2.5)),
                           float(np.percentile(v, 97.5))]
                 for rv, v in boot_fitted.items()}
    beta_ci = {c: [float(np.percentile([b[c] for b in boot_beta], 2.5)),
                   float(np.percentile([b[c] for b in boot_beta], 97.5))]
               for c in beta_fe}
    beta_mund, _, _ = fit_grad(grad, "mundlak")
    # LOSO on the gradient
    loso_grad = {}
    for drop in SITES:
        sub = grad[grad["site"] != drop]
        b, _, _ = fit_grad(sub, "fe_quad")
        keep = [s for s in SITES if s != drop]
        loso_grad[drop] = {
            "coef_rice": float(b["rice"]), "coef_rice2": float(b["rice2"]),
            "fitted_rho_rice0_avgFE": predict_fe(b, 0.0, keep),
            "fitted_rho_rice1_avgFE": predict_fe(b, 1.0, keep),
            "fitted_rho_rice0_minus_rice1": float(
                predict_fe(b, 0.0, keep) - predict_fe(b, 1.0, keep))}
    # equal-site-weight vs block-weight
    n_site = grad.groupby("site")["z"].transform("size")
    w_eq = (1.0 / n_site).to_numpy()
    w_eq = w_eq / w_eq.mean()
    beta_eq, _, _ = fit_grad(grad, "fe_quad", weights=w_eq)
    fitted_eq = {rv: predict_fe(beta_eq, rv) for rv in fitted}
    # composition: stratum x site + pooled vs within-site contrast
    grad["stratum"] = np.where(grad["rice"] >= 0.5, "rice_dominant",
                               np.where(grad["rice"] < 0.2, "low_rice",
                                        "mixed"))
    comp = (grad.groupby(["stratum", "site"]).size()
            .unstack(fill_value=0))
    comp_share = comp.div(comp.sum(axis=1), axis=0)
    stratum_mean_z = grad.groupby("stratum")["z"].mean()
    within_parts = []
    for s in SITES:
        gs = grad[grad["site"] == s]
        if {"rice_dominant", "low_rice"} <= set(gs["stratum"].unique()):
            within_parts.append(
                gs[gs["stratum"] == "rice_dominant"]["z"].mean()
                - gs[gs["stratum"] == "low_rice"]["z"].mean())
    pooled_contrast_z = float(stratum_mean_z["rice_dominant"]
                              - stratum_mean_z["low_rice"])
    within_contrast_z = float(np.mean(within_parts)) if within_parts \
        else None
    gradient_out = {
        "n_blocks": int(len(grad)), "model": "POST HOC: Fisher-z(rho_RVI) "
        "~ rice + rice^2 + site fixed effects (OLS on per-block z)",
        "beta": {k: float(v) for k, v in beta_fe.items()},
        "beta_boot_ci_2km_500rep": beta_ci,
        "fitted_rho_at_rice": {str(k): v for k, v in fitted.items()},
        "fitted_rho_ci": fitted_ci,
        "mundlak_within_between": {k: float(v)
                                   for k, v in beta_mund.items()},
        "loso": loso_grad,
        "fitted_rho_equal_site_weight": {str(k): v
                                         for k, v in fitted_eq.items()},
        "beta_equal_site_weight": {k: float(v)
                                   for k, v in beta_eq.items()},
        "composition_counts": {str(i): {str(c): int(comp.loc[i, c])
                                        for c in comp.columns}
                               for i in comp.index},
        "composition_shares_within_stratum": {
            str(i): {str(c): float(comp_share.loc[i, c])
                     for c in comp_share.columns} for i in comp_share.index},
        "pooled_stratum_contrast_z_riceDom_minus_low": pooled_contrast_z,
        "mean_within_site_stratum_contrast_z": within_contrast_z,
        "composition_component_z": (pooled_contrast_z - within_contrast_z
                                    if within_contrast_z is not None
                                    else None),
        "ci_method": "2 km super-block bootstrap, 500 reps, seed "
                     f"{RNG_SEED} (cluster bootstrap over super-blocks "
                     "within the pooled block set)"}
    results["rice_gradient"] = gradient_out
    _checkpoint(results)
    grad.to_csv(RESULTS / "revB_gradient_blocks.csv", index=False)
    log(f"gradient fitted: {fitted}")

    # ---------- 4 covariate ladder
    for site in SITES:
        panels[site] = panels[site].copy()
        panels[site]["block_key"] = site + ":" + panels[site][
            "block_id"].astype(str)
    concat = pd.concat([panels[s] for s in SITES], ignore_index=True)
    ladder_out = {}
    # unique site-date support + VIF
    sd = concat.drop_duplicates(["site", "date_radar"])[
        ["site", "date_radar", "sm", "precip12", "t2m", "doy"]]
    uniq_dates = {s: int((sd["site"] == s).sum()) for s in SITES}
    from statsmodels.stats.outliers_influence import \
        variance_inflation_factor
    vif_df = sd[["sm", "precip12", "t2m", "doy"]].dropna()
    vif = {c: float(variance_inflation_factor(vif_df.to_numpy(), i))
           for i, c in enumerate(vif_df.columns)}
    corr_sd = vif_df.corr().round(3).to_dict()
    rice_vif_panel = concat[["sm", "precip12", "t2m",
                             "rice_share_2023"]].dropna()
    vif_panel = {c: float(variance_inflation_factor(
        rice_vif_panel.to_numpy(), i))
        for i, c in enumerate(rice_vif_panel.columns)}
    ladder_out["unique_site_dates_per_site"] = uniq_dates
    ladder_out["unique_site_dates_total"] = int(len(sd))
    ladder_out["vif_site_date_level"] = vif
    ladder_out["vif_panel_level_with_rice"] = vif_panel
    ladder_out["corr_site_date_level"] = {
        str(k): {str(k2): float(v2) for k2, v2 in v.items()}
        for k, v in corr_sd.items()}

    scopes = {s: panels[s] for s in SITES}
    scopes["pooled"] = concat
    frozen_d2 = {}
    for s in SITES + ["pooled"]:
        frozen_d2[s] = json.loads(
            (RESULTS / f"d_tests_{s}.json").read_text())[
            "D2_moisture_attenuation"]
    ladder_out["scopes"] = {}
    for scope, df in scopes.items():
        pooled_flag = scope == "pooled"
        rows = {}
        t_fit0 = time.time()
        base_beta = {}
        for name, terms in LADDER:
            # drop non-varying covariates exactly as 05b does
            use = [t for t in terms
                   if t.split(":")[0] not in df
                   or df[t.split(":")[0]].std(skipna=True) > 1e-6]
            m, d = fit_mixedlm_spec(df, use, pooled=pooled_flag)
            if m is None:
                rows[name] = {"status": "not_fitted"}
                continue
            rows[name] = {"status": "fitted", "n": int(len(d)),
                          "beta_hh": float(m.params["hh_db"]),
                          "beta_hv": float(m.params["hv_db"])}
            if name == "M0_unadjusted":
                base_beta = rows[name]
        fit_secs = time.time() - t_fit0
        for name, r in rows.items():
            if r.get("status") == "fitted" and base_beta:
                for coef, key in (("hh_db", "beta_hh"), ("hv_db", "beta_hv")):
                    b0 = base_beta[key]
                    r[f"delta_{key}_vs_M0"] = float(r[key] - b0)
                    r[f"attenuation_{coef}_vs_M0"] = (
                        float((b0 - r[key]) / b0) if abs(b0) > 1e-8
                        else None)
        # frozen-formula verification (no t2m; 05b covariate filter)
        use_frozen = [t for t in FROZEN_TERMS
                      if df[t.split(":")[0]].std(skipna=True) > 1e-6]
        mf, _ = fit_mixedlm_spec(df, use_frozen, pooled=pooled_flag)
        ver = {}
        if mf is not None:
            fz = frozen_d2[scope]
            ver = {"beta_hh_frozen_formula": float(mf.params["hh_db"]),
                   "beta_hh_frozen_file": fz["hh_db"]["beta_adjusted"],
                   "attenuation_hh_frozen_formula": float(
                       (base_beta["beta_hh"] - mf.params["hh_db"])
                       / base_beta["beta_hh"]),
                   "attenuation_hh_frozen_file":
                       fz["hh_db"]["attenuation_frac"]}
        ladder_out["scopes"][scope] = {
            "ladder": rows, "frozen_verification": ver,
            "ladder_fit_seconds_total": fit_secs}
        log(f"ladder {scope}: {fit_secs:.1f}s ver={ver}")

    results["covariate_ladder"] = ladder_out
    _checkpoint(results)

    # ---- bootstrap convergence for FULL-ladder (M4) HH attenuation
    boot_conv = {}
    for scope in SITES + ["pooled"]:
        df = scopes[scope].copy()
        pooled_flag = scope == "pooled"
        df["sb"] = [(b // 40) // 4 * 100 + (b % 40) // 4
                    for b in df["block_id"]]
        df["sb_key"] = df["site"] + ":" + df["sb"].astype(str) \
            if pooled_flag else df["sb"].astype(str)
        groups = {k: g for k, g in df.groupby("sb_key")}
        keys = list(groups)
        rng = np.random.default_rng(7)  # frozen D2 bootstrap seed
        terms_full = [t for t in LADDER[-1][1]
                      if df[t.split(":")[0]].std(skipna=True) > 1e-6]
        # time one replicate
        t_rep = time.time()
        atts = []
        checkpoints = {}
        target = 1000 if not pooled_flag else 400
        max_secs = 600 if not pooled_flag else 900
        rep = 0
        rep_secs = None
        while rep < target and time.time() - t_rep < max_secs:
            pick = rng.choice(keys, size=len(keys), replace=True)
            parts = []
            for j, k in enumerate(pick):
                g = groups[k].copy()
                g["block_key"] = g["block_key"] + f"#{j}"
                parts.append(g)
            boot = pd.concat(parts)
            mb, _ = fit_mixedlm_spec(boot, [], pooled=pooled_flag)
            ma, _ = fit_mixedlm_spec(boot, terms_full, pooled=pooled_flag)
            rep += 1
            if rep == 1:
                rep_secs = time.time() - t_rep
            if mb is not None and ma is not None \
                    and abs(mb.params["hh_db"]) > 1e-12:
                atts.append(float((mb.params["hh_db"]
                                   - ma.params["hh_db"])
                                  / mb.params["hh_db"]))
            if rep in (10, 25, 50, 100, 200, 400, 800, 1000) \
                    and len(atts) >= 10:
                lo, hi = np.percentile(atts, [2.5, 97.5])
                checkpoints[str(rep)] = {"n_ok": len(atts),
                                         "ci": [float(lo), float(hi)],
                                         "ci_width": float(hi - lo)}
        lo, hi = (np.percentile(atts, [2.5, 97.5]) if len(atts) >= 10
                  else (None, None))
        boot_conv[scope] = {
            "target_reps": target, "reps_attempted": rep,
            "n_ok": len(atts), "seconds_per_rep_first": rep_secs,
            "attenuation_M4_hh_bootstrap_95ci":
                [float(lo), float(hi)] if lo is not None else None,
            "checkpoints": checkpoints}
        log(f"boot {scope}: {rep} reps, {len(atts)} ok, "
            f"CI={boot_conv[scope]['attenuation_M4_hh_bootstrap_95ci']}")
    ladder_out["bootstrap_convergence_M4_HH"] = boot_conv
    results["covariate_ladder"] = ladder_out

    with open(RESULTS / "revB_statistics.json", "w") as f:
        json.dump(results, f, indent=1, default=str)
    log("DONE")


def _checkpoint(results):
    with open(RESULTS / "revB_statistics_partial.json", "w") as f:
        json.dump(results, f, indent=1, default=str)


if __name__ == "__main__":
    main()
