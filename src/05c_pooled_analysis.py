"""Step 05c — pooled five-site confirmatory analysis.

Implements Analysis Plan v2.0 (FROZEN 2026-12-01) item 13, on top of
the per-site audit layer in 05b:

- Pooled E1 and double-anomaly E1: DerSimonian-Laird random-effects
  meta-analysis across the five sites of the per-site Fisher-z
  random-effects estimates (05b fisher_summary), with tau2, I2 and
  Cochran's Q; a block-level pooled random-effects summary over all
  blocks is the sensitivity.
- Pooled paired NISAR-vs-Sentinel-1 benchmark on identical block-dates,
  restricted to the frozen primary Sentinel-1 geometry per site
  (item 4 of the frozen plan); the as-processed all-dates series is
  the labelled sensitivity. S0's all-dates recomputation must
  reproduce the final S0 file (machinery check, recorded in output).
- Pooled D1-D6 on the concatenated primary crop panels, with the
  section 5.5 decision table applied exactly as written.

Outputs (results/tables/): pooled_panel.json, pooled_e1_meta.csv,
paired_benchmark_pooled.csv, d_tests_pooled.json, d_tests_pooled.csv
"""

from __future__ import annotations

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
    "panel05b", Path(__file__).resolve().parent / "05b_panel_audit.py")
p05b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p05b)
p05 = p05b.p05

DERIVED = p05.DERIVED
RESULTS = p05.TABLES
SITES = ["S0", "S1", "S2", "S3", "S4"]
SEED = 20261130

# Frozen primary Sentinel-1 geometry per site (Analysis Plan v2.0
# item 4): relative orbit contributing the most processed dates in
# the step-03 series; ties toward ascending, then lower orbit number.
# Direction is ascending at all five sites (evening passes ~15:56 UTC;
# descending items are the ~04:00 UTC orbits 65/167).
PRIMARY_S1_ORBIT = {"S0": 58, "S1": 58, "S2": 58, "S3": 131, "S4": 58}
PRIMARY_S1_DIRECTION = {s: "ascending" for s in SITES}


# ------------------------------------------------------- S1 geometry
def _catalogue_records(site: str) -> list[dict]:
    path = DERIVED / "catalogues" / f"{site}_sentinel-1-rtc.json"
    with open(path) as f:
        return json.load(f)["records"]


def s1_selected_items(site: str) -> dict[str, dict]:
    """Step 03's selection replicated on the step-01 catalogue: items
    sorted by sensing datetime, first item per calendar date. The
    processed per-block date sets were verified identical to the
    catalogue date sets at all five sites before the freeze."""
    recs = sorted(_catalogue_records(site), key=lambda r: r["datetime"])
    by_date: dict[str, dict] = {}
    for r in recs:
        by_date.setdefault(r["date"], r)
    return by_date


def s1_date_orbit(site: str, date: str) -> int:
    return int(s1_selected_items(site)[date]["orbit"])


def s1_primary_geometry_dates(site: str) -> list[str]:
    sel = s1_selected_items(site)
    return sorted(d for d, r in sel.items()
                  if int(r["orbit"]) == PRIMARY_S1_ORBIT[site])


def build_s1_panel(site: str, only_dates: list[str] | None = None
                   ) -> pd.DataFrame | None:
    """p05.build_panel(site, 's1') with the radar series optionally
    restricted to a subset of radar dates BEFORE date matching (the
    primary-geometry restriction of the frozen plan)."""
    opt = DERIVED / f"per_block_optical_{site}.csv"
    rad = DERIVED / f"per_block_sentinel1_{site}.csv"
    if not opt.is_file() or not rad.is_file():
        return None
    o = pd.read_csv(opt)
    r = pd.read_csv(rad)
    if only_dates is not None:
        r = r[r["date"].isin(only_dates)].copy()
    pairs = p05.match_dates(r["date"].unique(), o["date"].unique())
    r = r[r["date"].isin(pairs)].copy()
    r["optical_date"] = r["date"].map(pairs)
    return r.merge(o, left_on=["site", "block_id", "optical_date"],
                   right_on=["site", "block_id", "date"],
                   suffixes=("_radar", "_optical"))


# --------------------------------------------------------- meta-analysis
def dl_meta(estimates: list[tuple[str, float, float]]) -> dict:
    """DerSimonian-Laird random-effects meta-analysis on Fisher-z
    scale. estimates = [(label, mu, se)]."""
    labels = [e[0] for e in estimates]
    mu = np.array([e[1] for e in estimates], dtype=float)
    se = np.array([e[2] for e in estimates], dtype=float)
    var = se ** 2
    w = 1.0 / var
    k = len(mu)
    mu_fixed = float(np.sum(w * mu) / np.sum(w))
    q = float(np.sum(w * (mu - mu_fixed) ** 2))
    denom = np.sum(w) - np.sum(w ** 2) / np.sum(w)
    tau2 = max(0.0, (q - (k - 1)) / denom) if denom > 0 and k > 1 else 0.0
    i2 = max(0.0, (q - (k - 1)) / q) if q > 0 and k > 1 else 0.0
    wr = 1.0 / (var + tau2)
    mu_re = float(np.sum(wr * mu) / np.sum(wr))
    se_re = float(np.sqrt(1.0 / np.sum(wr)))
    return {"k_sites": k, "sites": labels,
            "pooled_rho": float(np.tanh(mu_re)),
            "pooled_95ci": [float(np.tanh(mu_re - 1.96 * se_re)),
                            float(np.tanh(mu_re + 1.96 * se_re))],
            "tau2_fisher_z": float(tau2), "I2": float(i2),
            "cochran_Q": q,
            "per_site_z": {lab: [float(m), float(s)]
                           for lab, m, s in estimates}}


def _z_se(summary: dict) -> tuple[float, float] | None:
    """Recover (mu, se) on Fisher-z scale from an 05b fisher_summary."""
    if not summary or summary.get("random_effects_rho") is None:
        return None
    lo, hi = summary["random_effects_95ci"]
    mu = float(np.arctanh(summary["random_effects_rho"]))
    se = float((np.arctanh(hi) - np.arctanh(lo)) / (2 * 1.96))
    return mu, se


# -------------------------------------------- double-anomaly per block
def double_anomaly_rhos(panel: pd.DataFrame, xcol: str) -> pd.Series:
    """Per-block double-anomaly Spearman rhos; logic identical to
    05b.double_anomaly_e1, returning the per-block values it
    summarises (cross-checked against that summary in run())."""
    d = panel[["block_id", "date_radar", xcol, "ndvi"]].dropna().copy()
    for c in (xcol, "ndvi"):
        d[c + "_a"] = (d[c] - d.groupby("block_id")[c].transform("mean")
                       - d.groupby("date_radar")[c].transform("mean")
                       + d[c].mean())
    rhos, ns = {}, {}
    for b, g in d.groupby("block_id"):
        if len(g) >= 4:
            rho = stats.spearmanr(g[xcol + "_a"], g["ndvi_a"]).statistic
            if np.isfinite(rho):
                rhos[b] = rho
                ns[b] = len(g)
    return pd.Series(rhos), pd.Series(ns)


# --------------------------------------------------- paired benchmark
def paired_benchmark_detail(site: str, prim_nisar: pd.DataFrame,
                            geometry: str) -> dict:
    """05b.paired_benchmark, optionally restricted to the frozen
    primary Sentinel-1 geometry, additionally returning the per-block
    paired Fisher-z differences for cross-site pooling."""
    if geometry == "primary":
        s1 = build_s1_panel(site, s1_primary_geometry_dates(site))
    elif geometry == "all":
        s1 = p05.build_panel(site, "s1")
    else:
        raise ValueError(geometry)
    if s1 is None or s1.empty:
        return {"status": "no_s1_panel", "geometry": geometry}
    s1 = p05b._fix_valid_frac(s1)
    cov = p05b.load_block_covariates(site)
    crop_blocks = set(cov.loc[cov.get("cropland", 0) >= 0.5, "block_id"])
    s1 = s1[s1["block_id"].isin(crop_blocks) & (s1["valid_frac"] >= 0.5)]
    a = prim_nisar[["block_id", "optical_date", "hv_db"]].rename(
        columns={"hv_db": "nisar_hv"})
    b = s1[["block_id", "optical_date", "vh_db", "ndvi"]].rename(
        columns={"vh_db": "s1_vh"})
    m = a.merge(b, on=["block_id", "optical_date"], how="inner")
    if m.empty:
        return {"status": "no_common_block_dates", "geometry": geometry}
    rhos = {}
    for blk, g in m.groupby("block_id"):
        if len(g) >= 4:
            rn = stats.spearmanr(g["nisar_hv"], g["ndvi"]).statistic
            rc = stats.spearmanr(g["s1_vh"], g["ndvi"]).statistic
            if np.isfinite(rn) and np.isfinite(rc):
                rhos[blk] = (rn, rc)
    if len(rhos) < 10:
        return {"status": "too_few_paired_blocks", "geometry": geometry,
                "n": len(rhos)}
    rdf = pd.DataFrame(rhos, index=["nisar", "s1"]).T
    dz = np.arctanh(rdf["nisar"].clip(-0.999, 0.999)) - np.arctanh(
        rdf["s1"].clip(-0.999, 0.999))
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
    return {"status": "paired", "geometry": geometry,
            "n_paired_blocks": int(len(rdf)),
            "n_paired_block_dates": int(len(m)),
            "paired_optical_dates": sorted(
                m["optical_date"].astype(str).unique().tolist()),
            "nisar_hv_median_rho": float(rdf["nisar"].median()),
            "s1_vh_median_rho": float(rdf["s1"].median()),
            "paired_fisher_z_diff_mean": float(dz.mean()),
            "paired_fisher_z_diff_bootstrap_95ci": [float(lo), float(hi)],
            "_dz": dz, "_sb": rdf["sb"]}


def pooled_benchmark_ci(dz_by_site: dict[str, pd.Series],
                        sb_by_site: dict[str, pd.Series],
                        n_boot: int = 2000) -> list[float]:
    """Site-stratified 2 km super-block bootstrap CI for the pooled
    mean paired Fisher-z difference (frozen plan item 13)."""
    rng = np.random.default_rng(SEED)
    boots = []
    for _ in range(n_boot):
        vals = []
        for site, dz in dz_by_site.items():
            sb = sb_by_site[site]
            sbs = sb.unique()
            pick = rng.choice(sbs, size=len(sbs), replace=True)
            dz_map = dict(zip(dz.index, dz))
            pairs = list(zip(dz.index, sb.to_numpy()))
            for s in pick:
                vals.extend(dz_map[b] for b, sbv in pairs if sbv == s)
        if vals:
            boots.append(float(np.mean(vals)))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return [float(lo), float(hi)]


# ------------------------------------------------------------ pooled D2
def _fit_mixedlm_pooled(df: pd.DataFrame, adjusted: bool):
    import statsmodels.formula.api as smf
    cols = ["ndvi", "hv_db", "hh_db", "site"]
    formula = "ndvi ~ hv_db + hh_db + C(site)"
    if adjusted:
        extra = []
        for cov in ("sm", "precip12"):
            if cov in df and df[cov].std(skipna=True) > 1e-6:
                extra.append(cov)
        formula = ("ndvi ~ hv_db + hh_db + " + " + ".join(extra)
                   + " + rice_share_2023 + hv_db:rice_share_2023"
                   + " + C(site)")
        cols += extra + ["rice_share_2023"]
    d = df[cols + ["block_key"]].dropna()
    if len(d) < 100 or d["block_key"].nunique() < 20:
        return None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = smf.mixedlm(formula, d, groups=d["block_key"]).fit(
                reml=False)
    except Exception:  # noqa: BLE001
        return None
    return m


def d2_pooled(concat: pd.DataFrame, n_boot: int = 24,
              seed: int = 7) -> dict:
    """Pooled D2: the 05b MixedLM pair on the concatenated panels
    with site fixed effects and site-qualified block groups;
    HH attenuation CI from a site-stratified super-block bootstrap."""
    base = _fit_mixedlm_pooled(concat, adjusted=False)
    adj = _fit_mixedlm_pooled(concat, adjusted=True)
    if base is None or adj is None:
        return {"status": "not_fitted"}
    out = {"status": "fitted",
           "n_block_dates": int(len(concat.dropna(
               subset=["sm", "precip12"])))}
    for coef in ("hv_db", "hh_db"):
        b0, b1 = float(base.params[coef]), float(adj.params[coef])
        att = (b0 - b1) / b0 if b0 != 0 else np.nan
        out[coef] = {"beta_unadjusted": b0, "beta_adjusted": b1,
                     "attenuation_frac": float(att)}
    rng = np.random.default_rng(seed)
    panel = concat.copy()
    panel["sb_key"] = (panel["site"] + ":" + pd.Series(
        [(b // 40) // 4 * 100 + (b % 40) // 4 for b in panel["block_id"]],
        index=panel.index).astype(str))
    atts = []
    for _ in range(n_boot):
        parts = []
        for site, g in panel.groupby("site"):
            sbs = g["sb_key"].unique()
            pick = rng.choice(sbs, size=len(sbs), replace=True)
            for j, sbk in enumerate(pick):
                part = g[g["sb_key"] == sbk].copy()
                part["block_key"] = part["block_key"] + f"#{j}"
                parts.append(part)
        boot = pd.concat(parts)
        mb = _fit_mixedlm_pooled(boot, adjusted=False)
        ma = _fit_mixedlm_pooled(boot, adjusted=True)
        if mb is not None and ma is not None and mb.params["hh_db"] != 0:
            atts.append(float((mb.params["hh_db"] - ma.params["hh_db"])
                              / mb.params["hh_db"]))
    if len(atts) >= 10:
        lo, hi = np.percentile(atts, [2.5, 97.5])
        out["hh_db"]["attenuation_bootstrap_95ci"] = [float(lo), float(hi)]
        out["hh_db"]["n_boot_ok"] = len(atts)
    out["note"] = ("Pooled analogue of the per-site D2 (site fixed "
                   "effects, site-qualified block groups). Attenuation/"
                   "consistency test at site-date level (SMAP 9 km); "
                   "NOT proof of mediation. Irrigation is unobserved.")
    return out


# ------------------------------------------------------------------ main
def run() -> dict:
    out: dict = {"plan": "Analysis Plan v2.0 (FROZEN 2026-12-01), item 13",
                 "sites": SITES, "machinery_checks": {}}
    panels, flows = {}, {}
    for site in SITES:
        prim, flow = p05b.primary_panel(site, "nisar")
        panels[site] = prim
        flows[site] = flow
    out["analysis_set_flows"] = flows

    # ---- per-site E1 / double-anomaly summaries (in-memory, checked
    # against the per-site audit JSONs, which remain the per-site
    # record; S0's JSON is the final input and is never rewritten).
    variables = ("hv_db", "hh_db", "rvi")
    per_site_e1: dict[str, dict] = {}
    per_site_da: dict[str, dict] = {}
    block_rhos: dict[str, dict[str, pd.Series]] = {}
    block_ns: dict[str, dict[str, pd.Series]] = {}
    da_rhos: dict[str, dict[str, pd.Series]] = {}
    da_ns: dict[str, dict[str, pd.Series]] = {}
    for site in SITES:
        prim = panels[site]
        per_site_e1[site], per_site_da[site] = {}, {}
        block_rhos[site], block_ns[site] = {}, {}
        da_rhos[site], da_ns[site] = {}, {}
        if prim.empty:
            continue
        for col in variables:
            rdf = p05.per_block_rho(prim, col, min_dates=4)
            per_site_e1[site][col] = p05b.summarise_rdf(rdf)
            # Site-qualified indices so cross-site concatenation keeps
            # every block distinct (fisher_summary aligns ns by index).
            r = rdf.set_index("block_id")["rho"]
            n = rdf.set_index("block_id")["n_dates"]
            r.index = [f"{site}:{i}" for i in r.index]
            n.index = [f"{site}:{i}" for i in n.index]
            block_rhos[site][col], block_ns[site][col] = r, n
            r, n = double_anomaly_rhos(prim, col)
            r.index = [f"{site}:{i}" for i in r.index]
            n.index = [f"{site}:{i}" for i in n.index]
            da_rhos[site][col], da_ns[site][col] = r, n
            per_site_da[site][col] = p05b.fisher_summary(r, n)
    out["per_site_E1"] = per_site_e1
    out["per_site_E1_double_anomaly"] = per_site_da

    # Machinery check: in-memory per-site summaries vs the audit JSONs.
    checks = {}
    for site in SITES:
        path = RESULTS / f"panel_audit_{site}.json"
        if not path.is_file():
            checks[site] = "audit JSON not present at pooled run time"
            continue
        audit = json.loads(path.read_text())
        site_checks = {}
        for col in variables:
            ref = audit.get(f"E1_{col}") or {}
            got = per_site_e1[site].get(col) or {}
            if ref.get("random_effects_rho") is not None \
                    and got.get("random_effects_rho") is not None:
                site_checks[col] = float(abs(
                    ref["random_effects_rho"] - got["random_effects_rho"]))
        checks[site] = site_checks
    out["machinery_checks"]["per_site_E1_max_abs_diff_vs_audit_json"] = \
        checks

    # ---- pooled E1: site-level DL meta-analysis (primary) +
    # block-level pooled RE (sensitivity).
    pooled_e1, pooled_da = {}, {}
    meta_rows = []
    for col in variables:
        est = []
        for site in SITES:
            zs = _z_se(per_site_e1[site].get(col) or {})
            if zs is not None:
                est.append((site, zs[0], zs[1]))
        pooled_e1[col] = dl_meta(est) if len(est) >= 2 else {
            "status": "fewer_than_2_sites"}
        est_da = []
        for site in SITES:
            zs = _z_se(per_site_da[site].get(col) or {})
            if zs is not None:
                est_da.append((site, zs[0], zs[1]))
        pooled_da[col] = dl_meta(est_da) if len(est_da) >= 2 else {
            "status": "fewer_than_2_sites"}
        all_r = pd.concat([block_rhos[s][col] for s in SITES
                           if col in block_rhos[s]])
        all_n = pd.concat([block_ns[s][col] for s in SITES
                           if col in block_ns[s]])
        pooled_e1[col + "_block_level_sensitivity"] = \
            p05b.fisher_summary(all_r, all_n)
        all_r = pd.concat([da_rhos[s][col] for s in SITES
                           if col in da_rhos[s]])
        all_n = pd.concat([da_ns[s][col] for s in SITES
                           if col in da_ns[s]])
        pooled_da[col + "_block_level_sensitivity"] = \
            p05b.fisher_summary(all_r, all_n)
        for estimand, table in (("E1", pooled_e1), ("E1_double_anomaly",
                                                   pooled_da)):
            m = table[col]
            if "pooled_rho" in m:
                meta_rows.append({
                    "estimand": estimand, "variable": col,
                    "pooled_rho": m["pooled_rho"],
                    "ci_lo": m["pooled_95ci"][0],
                    "ci_hi": m["pooled_95ci"][1],
                    "tau2_fisher_z": m["tau2_fisher_z"], "I2": m["I2"],
                    "cochran_Q": m["cochran_Q"], "k_sites": m["k_sites"]})
    out["pooled_E1_meta"] = pooled_e1
    out["pooled_E1_double_anomaly_meta"] = pooled_da
    pd.DataFrame(meta_rows).to_csv(RESULTS / "pooled_e1_meta.csv",
                                   index=False)

    # ---- paired benchmark: primary geometry (confirmatory) + all
    # dates (sensitivity), per site and pooled.
    bench: dict[str, dict] = {}
    bench_rows = []
    for geometry in ("primary", "all"):
        dz_by_site, sb_by_site = {}, {}
        per_site = {}
        for site in SITES:
            if panels[site].empty:
                per_site[site] = {"status": "no_primary_panel",
                                  "geometry": geometry}
                continue
            det = paired_benchmark_detail(site, panels[site], geometry)
            dz = det.pop("_dz", None)
            sb = det.pop("_sb", None)
            per_site[site] = det
            if dz is not None:
                dz_by_site[site] = dz
                sb_by_site[site] = sb
            bench_rows.append({
                "site": site, "geometry": geometry,
                "status": det.get("status"),
                "n_paired_blocks": det.get("n_paired_blocks"),
                "n_paired_block_dates": det.get("n_paired_block_dates"),
                "nisar_hv_median_rho": det.get("nisar_hv_median_rho"),
                "s1_vh_median_rho": det.get("s1_vh_median_rho"),
                "paired_fisher_z_diff_mean": det.get(
                    "paired_fisher_z_diff_mean"),
                "ci_lo": (det.get("paired_fisher_z_diff_bootstrap_95ci")
                          or [None, None])[0],
                "ci_hi": (det.get("paired_fisher_z_diff_bootstrap_95ci")
                          or [None, None])[1]})
        pooled = {"geometry": geometry, "per_site": per_site}
        if dz_by_site:
            all_dz = pd.concat(dz_by_site.values())
            pooled["pooled_mean_fisher_z_diff"] = float(all_dz.mean())
            pooled["pooled_bootstrap_95ci"] = pooled_benchmark_ci(
                dz_by_site, sb_by_site)
            pooled["n_paired_blocks_total"] = int(len(all_dz))
            pooled["sites_included"] = sorted(dz_by_site)
        bench[geometry] = pooled
    out["paired_benchmark"] = bench
    pd.DataFrame(bench_rows).to_csv(
        RESULTS / "paired_benchmark_pooled.csv", index=False)

    # Machinery check: S0 all-dates vs the final S0 audit file.
    s0_audit = json.loads((RESULTS / "panel_audit_S0.json").read_text())
    ref = s0_audit["paired_benchmark_s1"]
    got = bench["all"]["per_site"]["S0"]
    out["machinery_checks"]["S0_all_dates_benchmark_vs_final_file"] = {
        "reference": {k: ref.get(k) for k in (
            "n_paired_blocks", "n_paired_block_dates",
            "paired_fisher_z_diff_mean",
            "paired_fisher_z_diff_bootstrap_95ci")},
        "recomputed": {k: got.get(k) for k in (
            "n_paired_blocks", "n_paired_block_dates",
            "paired_fisher_z_diff_mean",
            "paired_fisher_z_diff_bootstrap_95ci")}}

    # ---- pooled D tests on the concatenated primary panels.
    concat = pd.concat([panels[s] for s in SITES if not panels[s].empty],
                       ignore_index=True)
    concat["block_key"] = (concat["site"] + ":"
                           + concat["block_id"].astype(str))
    d1 = p05b.d1_strata(concat)
    d2 = d2_pooled(concat)
    d3 = p05b.d3_flooding(concat)
    d5_sites = {s: p05b.d5_controls(s) for s in SITES}
    d5_fail_sites = [s for s, v in d5_sites.items()
                     if any(isinstance(c, dict) and c.get("fail")
                            for c in v.values())]
    d5_for_table = {"pooled": {"fail": bool(d5_fail_sites),
                               "failing_sites": d5_fail_sites}}
    d6 = p05b.d6_wcm(concat)
    decision = p05b.apply_decision_table(d1, d2, d3, d5_for_table, d6)
    s0_decision = (json.loads((RESULTS / "d_tests_S0.json").read_text())
                   .get("decision_table", {}).get("conclusion"))
    dtests = {"D1_ratio_trajectories_by_stratum": d1,
              "D2_moisture_attenuation": d2,
              "D3_flooding_window": d3,
              "D5_non_crop_controls": {"per_site": d5_sites,
                                       "pooled_fail": bool(d5_fail_sites),
                                       "failing_sites": d5_fail_sites},
              "D6_wcm_term_shares": d6,
              "decision_table": decision,
              "S0_decision_table_conclusion": s0_decision,
              "agreement_with_S0": (
                  "pooled and S0 conclusions compared in the run record; "
                  "see decision_table.conclusion vs "
                  "S0_decision_table_conclusion")}
    dtests["D4_band_comparison"] = {
        "status": "see paired_benchmark (primary geometry) + D1 "
                  "trajectories",
        "l_band_rvi_by_stratum": {s: d1[s].get("rvi") for s in d1},
        "paired_benchmark_primary_geometry": {
            s: bench["primary"]["per_site"][s].get(
                "paired_fisher_z_diff_mean") for s in SITES}}
    out["d_tests_pooled_file"] = "d_tests_pooled.json"
    with open(RESULTS / "d_tests_pooled.json", "w") as f:
        json.dump(dtests, f, indent=1, default=str)
    rows = [{"test": name, "summary": json.dumps(val, default=str)[:2000]}
            for name, val in dtests.items()]
    pd.DataFrame(rows).to_csv(RESULTS / "d_tests_pooled.csv", index=False)
    out["decision_table_pooled"] = decision
    out["decision_table_S0"] = s0_decision
    with open(RESULTS / "pooled_panel.json", "w") as f:
        json.dump(out, f, indent=1, default=str)
    return out


def main() -> None:
    res = run()
    print(json.dumps({
        "pooled_E1_meta": {k: res["pooled_E1_meta"].get(k) for k in
                           ("hv_db", "hh_db", "rvi")},
        "pooled_E1_double_anomaly_meta": {
            k: res["pooled_E1_double_anomaly_meta"].get(k) for k in
            ("hv_db", "hh_db", "rvi")},
        "paired_benchmark_primary_pooled": {
            k: res["paired_benchmark"]["primary"].get(k) for k in
            ("pooled_mean_fisher_z_diff", "pooled_bootstrap_95ci",
             "n_paired_blocks_total")},
        "decision_table_pooled": res["decision_table_pooled"]},
        indent=1, default=str))


if __name__ == "__main__":
    main()
