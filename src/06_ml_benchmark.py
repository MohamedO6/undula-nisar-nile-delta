"""Step 06 — machine-learning added-value benchmark (secondary analysis).

Pre-specified in docs/ML_MODULE.md. This module is NOT the paper's primary
evidence: it is a predictive benchmark that asks one narrow question — do
NISAR GCOV features add out-of-sample predictive information about Landsat
NDVI dynamics beyond what Sentinel-1 (plus confounders) already provides?

Binding design points (see ML_MODULE.md for the full protocol):

- Targets are block-level NDVI *anomaly* (block-demeaned NDVI) and NDVI
  *first differences* on NISAR-matched dates. Raw NDVI is never a target:
  its level is dominated by static site/block identity, so predicting it
  would reward memorising geography, not radar information.
- Feature ablation: A = Sentinel-1 only, B = NISAR only, C = S1 + NISAR,
  D = C + confounders (SMAP, ERA5, rice share, day-of-year). All ablations
  are evaluated on identical common-support rows and identical folds, so
  C-vs-A and D-vs-C differences are paired. A null result (NISAR adds
  nothing) is a pre-accepted, reportable finding.
- Validation is Leave-One-Site-Out (primary) and spatially blocked folds
  over 2 km super-blocks (secondary; super-block definition identical to
  step 05). There is NO random row-wise cross-validation anywhere in this
  module: neighbouring blocks and repeated dates are strongly autocorrelated.
- All preprocessing (median imputation, scaling) lives inside an sklearn
  Pipeline fitted on training folds only.
- Date matching mirrors step 05 exactly (v1 rule: nearest unused optical
  date within +/-4 days, ties prefer the earlier date). Sentinel-1 dates
  are matched to NISAR dates with the same one-to-one rule and a
  pre-specified +/-6 day tolerance (half the 12-day Sentinel-1 repeat).
- Fixed seed (20261130, the frozen-plan seed used by step 05).

Usage:  python src/06_ml_benchmark.py [--sites S0 S1 ...]
Output: results/tables/ml_benchmark.json (always written; when the matched
panel is too small the file records status="insufficient_data" with the
diagnostics instead of metrics, and the exit code is still 0).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (BLOCKS_PER_SIDE, MAX_DATE_GAP_DAYS, SITES,  # noqa: E402
                    SUPERBLOCK_BLOCKS)

from sklearn.ensemble import HistGradientBoostingRegressor  # noqa: E402
from sklearn.impute import SimpleImputer  # noqa: E402
from sklearn.linear_model import Ridge  # noqa: E402
from sklearn.metrics import mean_squared_error, r2_score  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DERIVED = ROOT / "data" / "derived"
TABLES = ROOT / "results" / "tables"

SEED = 20261130  # frozen-plan seed (same discipline as step 05)

# ------------------------------------------------------------ pre-specified
# constants (frozen in docs/ML_MODULE.md before any ML result was seen)
S1_MAX_GAP_DAYS = 6        # NISAR->Sentinel-1 match tolerance (12-day repeat / 2)
SMAP_MAX_GAP_DAYS = 3      # SMAP daily gaps: nearest valid obs within +/-3 days
ERA5_WINDOW_DAYS = 12      # precip sum / t2m mean over [date-11, date]
MIN_DATES_PER_SITE = 4     # common-support NISAR dates a site needs to enter
MIN_DATES_DIFF = 5         # ... and for the first-difference task (>=4 diffs)
MIN_SITES_LOSO = 2         # LOSO needs at least two eligible sites
MIN_ROWS = 3000            # pooled common-support rows needed to model at all
N_SPATIAL_FOLDS = 5
PERM_REPEATS = 5
PERM_MAX_ROWS = 20000      # cap held-out rows for permutation importance

# Feature groups. Column names mirror the per-block CSVs exactly:
#   NISAR (per_block_nisar_*.csv): hh_db, hv_db, hh_minus_hv_db,
#       rvi_from_medians (renamed rvi_nisar on load)
#   Sentinel-1 (per_block_sentinel1_*.csv): vv_db, vh_db, rvi_s1
#       (vv_minus_vh_db is derived as vv_db - vh_db, mirroring hh_minus_hv_db)
#   Confounders: sm_daily (confounders_smap.csv), precip_mm / t2m_mean_c
#       (confounders_era5.csv, window-aggregated), rice_share_2023
#       (crop_shares_rice2023.csv), doy (day of year of the NISAR date)
FEATURE_GROUPS = {
    "sentinel1": ["vv_db", "vh_db", "vv_minus_vh_db", "rvi_s1"],
    "nisar": ["hh_db", "hv_db", "hh_minus_hv_db", "rvi_nisar"],
    "confounders": ["sm_daily", "precip_12d", "t2m_mean_12d",
                    "rice_share_2023", "doy"],
}
ABLATIONS = {
    "A_s1_only": ["sentinel1"],
    "B_nisar_only": ["nisar"],
    "C_s1_nisar": ["sentinel1", "nisar"],
    "D_full": ["sentinel1", "nisar", "confounders"],
}
TIME_VARYING = (FEATURE_GROUPS["sentinel1"] + FEATURE_GROUPS["nisar"]
                + ["sm_daily"])
MODELS = ["ridge", "hgb"]


def ablation_features(name: str) -> list[str]:
    """Ordered feature list for an ablation; groups are disjoint by design."""
    return [f for g in ABLATIONS[name] for f in FEATURE_GROUPS[g]]


# ---------------------------------------------------------------- matching
def match_dates(radar_dates, optical_dates, max_gap=MAX_DATE_GAP_DAYS):
    """v1 rule, identical to step 05: for each radar date, the nearest
    unused optical date within +/- max_gap days; ties prefer the earlier
    date. Selection is by date only. Pure function."""
    opt = sorted(dt.date.fromisoformat(d) for d in optical_dates)
    used, pairs = set(), {}
    for rd in sorted(radar_dates):
        r = dt.date.fromisoformat(rd)
        cands = [o for o in opt if o not in used
                 and abs((o - r).days) <= max_gap]
        if cands:
            best = min(cands, key=lambda o: (abs((o - r).days), o))
            used.add(best)
            pairs[rd] = best.isoformat()
    return pairs


def superblock_id(block_id: int) -> int:
    """2 km super-block id; identical definition to step 05."""
    br, bc = divmod(int(block_id), BLOCKS_PER_SIDE)
    return (br // SUPERBLOCK_BLOCKS) * (BLOCKS_PER_SIDE // SUPERBLOCK_BLOCKS) \
        + (bc // SUPERBLOCK_BLOCKS)


# ---------------------------------------------------------------- loading
def _read_csv(path: Path, **kw) -> pd.DataFrame:
    """Read a per-block CSV; one retry in case another pipeline step is
    appending to the file at this moment."""
    try:
        return pd.read_csv(path, **kw)
    except Exception:
        time.sleep(2.0)
        return pd.read_csv(path, **kw)


def load_confounders() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    smap = _read_csv(DERIVED / "confounders_smap.csv", comment="#")
    era5 = _read_csv(DERIVED / "confounders_era5.csv", comment="#")
    crop = _read_csv(DERIVED / "crop_shares_rice2023.csv", comment="#")
    return smap, era5, crop


def site_date_confounders(site: str, dates: list[str], smap: pd.DataFrame,
                          era5: pd.DataFrame) -> pd.DataFrame:
    """Site-date confounder features for each NISAR date.

    SMAP: sm_daily from the nearest day with a valid observation within
    +/-SMAP_MAX_GAP_DAYS (SMAP's 2-3 day revisit leaves genuine gaps).
    ERA5: precip_mm summed and t2m_mean_c averaged over the 12 days ending
    on (and including) the NISAR date — past data only, no look-ahead.
    Both are deterministic per (site, date); nothing is fitted, so this
    aggregation cannot leak information across CV folds.
    """
    sm = smap[smap["site"] == site].copy()
    sm["d"] = pd.to_datetime(sm["date"])
    sm = sm.dropna(subset=["sm_daily"]).sort_values("d")
    er = era5[era5["site"] == site].copy()
    er["d"] = pd.to_datetime(er["date"])
    rows = []
    for dstr in dates:
        d = pd.Timestamp(dstr)
        rec = {"site": site, "date": dstr, "sm_daily": np.nan,
               "precip_12d": np.nan, "t2m_mean_12d": np.nan}
        if len(sm):
            gap = (sm["d"] - d).abs().dt.days
            j = gap.idxmin()
            if gap.loc[j] <= SMAP_MAX_GAP_DAYS:
                rec["sm_daily"] = float(sm.loc[j, "sm_daily"])
        win = er[(er["d"] > d - pd.Timedelta(days=ERA5_WINDOW_DAYS))
                 & (er["d"] <= d)]
        if len(win):
            rec["precip_12d"] = float(win["precip_mm"].sum())
            rec["t2m_mean_12d"] = float(win["t2m_mean_c"].mean())
        rows.append(rec)
    return pd.DataFrame(rows)


def build_site_panel(site: str, smap: pd.DataFrame, era5: pd.DataFrame,
                     crop: pd.DataFrame) -> tuple[pd.DataFrame | None, dict]:
    """Common-support matched panel for one site.

    A NISAR date enters only if it has BOTH an optical match (+/-4 d,
    step-05 rule) and a Sentinel-1 match (+/-6 d), so ablations A-D are
    compared on identical rows. Returns (panel, diagnostics); panel is
    None when any input file is missing.
    """
    diag: dict = {"site": site}
    nis_p = DERIVED / f"per_block_nisar_{site}.csv"
    opt_p = DERIVED / f"per_block_optical_{site}.csv"
    s1_p = DERIVED / f"per_block_sentinel1_{site}.csv"
    for p in (nis_p, opt_p, s1_p):
        if not p.is_file():
            diag["reason"] = f"missing {p.name}"
            return None, diag
    nis = _read_csv(nis_p).rename(columns={"rvi_from_medians": "rvi_nisar"})
    opt = _read_csv(opt_p)
    s1 = _read_csv(s1_p)
    diag["n_nisar_dates"] = int(nis["date"].nunique())
    diag["n_optical_dates"] = int(opt["date"].nunique())
    diag["n_s1_dates"] = int(s1["date"].nunique())

    opt_pairs = match_dates(nis["date"].unique(), opt["date"].unique(),
                            MAX_DATE_GAP_DAYS)
    s1_pairs = match_dates(nis["date"].unique(), s1["date"].unique(),
                           S1_MAX_GAP_DAYS)
    diag["n_optical_matched"] = len(opt_pairs)
    diag["n_s1_matched"] = len(s1_pairs)
    common = sorted(set(opt_pairs) & set(s1_pairs))
    diag["n_common_dates"] = len(common)
    diag["common_dates"] = common
    if not common:
        diag["reason"] = "no NISAR date has both an optical and an S1 match"
        return pd.DataFrame(), diag

    nis = nis[nis["date"].isin(common)].copy()
    n_dup = int(nis.duplicated(subset=["site", "block_id", "date"]).sum())
    if n_dup:  # same date from two tracks: keep first, record it
        nis = nis.drop_duplicates(subset=["site", "block_id", "date"])
    diag["n_duplicate_block_dates_dropped"] = n_dup
    nis["optical_date"] = nis["date"].map(opt_pairs)
    nis["s1_date"] = nis["date"].map(s1_pairs)
    m = nis.merge(opt[["site", "block_id", "date", "ndvi"]],
                  left_on=["site", "block_id", "optical_date"],
                  right_on=["site", "block_id", "date"],
                  suffixes=("", "_optical")).drop(columns=["date_optical"])
    m = m.merge(s1[["site", "block_id", "date", "vv_db", "vh_db", "rvi_s1"]],
                left_on=["site", "block_id", "s1_date"],
                right_on=["site", "block_id", "date"],
                suffixes=("", "_s1")).drop(columns=["date_s1"])
    m["vv_minus_vh_db"] = m["vv_db"] - m["vh_db"]
    cr = crop[crop["site"] == site][["block", "rice_share_2023"]].rename(
        columns={"block": "block_id"})
    m = m.merge(cr, on="block_id", how="left")
    conf = site_date_confounders(site, common, smap, era5)
    m = m.merge(conf, on=["site", "date"], how="left")
    m["doy"] = pd.to_datetime(m["date"]).dt.day_of_year.astype(float)
    m["superblock"] = m["block_id"].map(superblock_id)
    keep = (["site", "block_id", "date", "optical_date", "s1_date", "track",
             "superblock", "ndvi"] + ablation_features("D_full"))
    m = m[keep].dropna(subset=["ndvi"])
    diag["n_rows"] = int(len(m))
    return m, diag


# ---------------------------------------------------------------- targets
def add_anomaly_target(panel: pd.DataFrame) -> pd.DataFrame:
    """ndvi_anomaly = NDVI minus the block's own mean over the matched
    panel. The centring uses only the block's own outcome series (never
    features, never other blocks or sites); it defines the estimand —
    within-block temporal variation — exactly as the within transformation
    does in the step-05 panel analysis. It is not a fitted preprocessing
    step, so it is computed once, before CV, by design (see ML_MODULE.md).
    """
    p = panel.sort_values(["site", "block_id", "date"]).copy()
    p["ndvi_anomaly"] = p["ndvi"] - p.groupby(
        ["site", "block_id"])["ndvi"].transform("mean")
    return p


def make_diff_panel(panel: pd.DataFrame) -> pd.DataFrame:
    """First-difference task: one row per (block, consecutive matched date
    pair). Target is d_ndvi; time-varying features (both radars + SMAP)
    enter as first differences, window/static confounders (precip_12d,
    t2m_mean_12d, rice_share_2023, doy) as levels at the later date — so
    FEATURE_GROUPS / ABLATIONS apply unchanged."""
    p = add_anomaly_target(panel) if "ndvi_anomaly" not in panel else panel
    out = []
    for _, g in p.groupby(["site", "block_id"], sort=False):
        g = g.sort_values("date")
        if len(g) < 2:
            continue
        d = g.iloc[1:].copy()
        d["d_ndvi"] = g["ndvi"].iloc[1:].values - g["ndvi"].iloc[:-1].values
        for col in TIME_VARYING:
            d[col] = g[col].iloc[1:].values - g[col].iloc[:-1].values
        out.append(d)
    if not out:
        return pd.DataFrame(columns=list(p.columns) + ["d_ndvi"])
    return pd.concat(out, ignore_index=True)


# ---------------------------------------------------------------- CV folds
def loso_splits(df: pd.DataFrame):
    """Leave-One-Site-Out: yields (held_out_site, train_idx, test_idx).
    Train and test sites are disjoint by construction."""
    sites = sorted(df["site"].unique())
    idx = np.arange(len(df))
    for s in sites:
        test = idx[df["site"].values == s]
        train = idx[df["site"].values != s]
        yield s, train, test


def spatial_splits(df: pd.DataFrame, n_splits: int = N_SPATIAL_FOLDS,
                   seed: int = SEED):
    """Spatially blocked folds: whole 2 km super-blocks (per site) are
    assigned to folds, so no super-block — and none of its autocorrelated
    blocks — appears on both sides of a fold. Yields (fold, train, test).
    """
    groups = (df["site"] + "_" + df["superblock"].astype(str))
    uniq = np.array(sorted(groups.unique()))
    rng = np.random.default_rng(seed)
    rng.shuffle(uniq)
    fold_of = {g: i % n_splits for i, g in enumerate(uniq)}
    fold_id = groups.map(fold_of).values
    idx = np.arange(len(df))
    for k in range(n_splits):
        test = idx[fold_id == k]
        train = idx[fold_id != k]
        if len(test) and len(train):
            yield k, train, test


# ---------------------------------------------------------------- models
def make_pipeline(kind: str) -> Pipeline:
    """Imputation (and scaling, for ridge) are Pipeline steps, so they are
    fitted on training folds only — never on the full panel."""
    if kind == "ridge":
        return Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("model", Ridge(alpha=1.0)),
        ])
    if kind == "hgb":
        return Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", HistGradientBoostingRegressor(
                random_state=SEED, max_iter=300, learning_rate=0.06,
                max_leaf_nodes=31)),
        ])
    raise ValueError(f"unknown model kind: {kind}")


def _finite(x) -> float | None:
    x = float(x)
    return x if np.isfinite(x) else None


def _metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = float(r2_score(y_true, y_pred)) if np.ptp(y_true) > 0 else np.nan
    return {"rmse": _finite(rmse), "r2": _finite(r2)}


def run_fold(X: pd.DataFrame, y: np.ndarray, train_idx: np.ndarray,
             test_idx: np.ndarray, kind: str):
    """Fit one pipeline on the training rows only; return (metrics, pipe).
    Exposed for the leakage unit test."""
    pipe = make_pipeline(kind)
    pipe.fit(X.iloc[train_idx], y[train_idx])
    pred = pipe.predict(X.iloc[test_idx])
    return _metrics(y[test_idx], pred), pipe


def grouped_permutation_importance(pipe: Pipeline, X_test: pd.DataFrame,
                                   y_test: np.ndarray, seed: int = SEED,
                                   n_repeats: int = PERM_REPEATS) -> dict:
    """Grouped permutation importance on held-out rows only: all features
    of a group are permuted jointly (same row permutation), so correlated
    features within a group cannot leak importance to each other. The
    score is the mean increase in RMSE over n_repeats permutations."""
    if len(X_test) > PERM_MAX_ROWS:
        rng0 = np.random.default_rng(seed)
        sel = np.sort(rng0.choice(len(X_test), PERM_MAX_ROWS, replace=False))
        X_test, y_test = X_test.iloc[sel], y_test[sel]
    base = float(np.sqrt(mean_squared_error(y_test, pipe.predict(X_test))))
    rng = np.random.default_rng(seed)
    out = {}
    for group, cols in FEATURE_GROUPS.items():
        cols = [c for c in cols if c in X_test.columns]
        if not cols:
            continue
        deltas = []
        for _ in range(n_repeats):
            Xp = X_test.copy()
            perm = rng.permutation(len(Xp))
            Xp.loc[:, cols] = Xp[cols].values[perm]
            rmse = float(np.sqrt(mean_squared_error(
                y_test, pipe.predict(Xp))))
            deltas.append(rmse - base)
        out[group] = {"delta_rmse_mean": _finite(np.mean(deltas)),
                      "delta_rmse_sd": _finite(np.std(deltas))}
    return out


def run_cv(df: pd.DataFrame, target: str, scheme: str) -> dict:
    """Run all ablations x models over one CV scheme; paired fold metrics,
    ablation deltas, and grouped permutation importance (full ablation,
    tree model) computed on held-out folds only."""
    splits = (loso_splits(df) if scheme == "loso" else spatial_splits(df))
    folds = list(splits)
    y = df[target].values
    res: dict = {"scheme": scheme, "target": target, "n_folds": len(folds),
                 "ablations": {}, "deltas": {}, "permutation_importance": {}}
    fold_metrics: dict = {}
    for abl in ABLATIONS:
        cols = ablation_features(abl)
        X = df[cols]
        for kind in MODELS:
            key = f"{abl}|{kind}"
            fold_metrics[key] = []
            for fold_id, tr, te in folds:
                met, _ = run_fold(X, y, tr, te, kind)
                fold_metrics[key].append(
                    {"fold": str(fold_id), "n_train": int(len(tr)),
                     "n_test": int(len(te)), **met})
            rms = [f["rmse"] for f in fold_metrics[key] if f["rmse"] is not None]
            r2s = [f["r2"] for f in fold_metrics[key] if f["r2"] is not None]
            res["ablations"][key] = {
                "features": cols, "folds": fold_metrics[key],
                "rmse_mean": _finite(np.mean(rms)) if rms else None,
                "rmse_sd": _finite(np.std(rms)) if rms else None,
                "r2_mean": _finite(np.mean(r2s)) if r2s else None,
                "r2_sd": _finite(np.std(r2s)) if r2s else None}
    # paired deltas on identical folds: C vs A (NISAR added value over S1)
    # and D vs C (confounder added value over both radars). Negative
    # delta_rmse = the added group improves prediction.
    for kind in MODELS:
        for hi, lo, label in (("C_s1_nisar", "A_s1_only", "C_minus_A"),
                              ("D_full", "C_s1_nisar", "D_minus_C")):
            a = {f["fold"]: f for f in fold_metrics[f"{lo}|{kind}"]}
            b = {f["fold"]: f for f in fold_metrics[f"{hi}|{kind}"]}
            common = sorted(set(a) & set(b))
            drmse = [b[f]["rmse"] - a[f]["rmse"] for f in common
                     if a[f]["rmse"] is not None and b[f]["rmse"] is not None]
            dr2 = [b[f]["r2"] - a[f]["r2"] for f in common
                   if a[f]["r2"] is not None and b[f]["r2"] is not None]
            res["deltas"][f"{label}|{kind}"] = {
                "delta_rmse_mean": _finite(np.mean(drmse)) if drmse else None,
                "delta_r2_mean": _finite(np.mean(dr2)) if dr2 else None,
                "n_paired_folds": len(drmse)}
    # grouped permutation importance: fullest ablation, tree model
    full = "D_full" if all(c in df.columns
                           for c in ablation_features("D_full")) else "C_s1_nisar"
    X = df[ablation_features(full)]
    per_fold = []
    for fold_id, tr, te in folds:
        _, pipe = run_fold(X, y, tr, te, "hgb")
        imp = grouped_permutation_importance(pipe, X.iloc[te], y[te])
        per_fold.append({"fold": str(fold_id), "groups": imp})
    agg = {}
    for group in FEATURE_GROUPS:
        vals = [f["groups"][group]["delta_rmse_mean"] for f in per_fold
                if group in f["groups"]
                and f["groups"][group]["delta_rmse_mean"] is not None]
        if vals:
            agg[group] = {"delta_rmse_mean": _finite(np.mean(vals)),
                          "delta_rmse_sd": _finite(np.std(vals)),
                          "n_folds": len(vals)}
    res["permutation_importance"] = {"ablation": full, "model": "hgb",
                                     "per_fold": per_fold, "mean": agg}
    return res


# ---------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sites", nargs="*", default=list(SITES))
    ap.add_argument("--out", default=str(TABLES / "ml_benchmark.json"))
    args = ap.parse_args()

    import sklearn
    out: dict = {
        "module": "06_ml_benchmark",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "seed": SEED,
        "sklearn_version": sklearn.__version__,
        "design": {
            "targets": ["ndvi_anomaly", "d_ndvi"],
            "feature_groups": FEATURE_GROUPS,
            "ablations": {k: ablation_features(k) for k in ABLATIONS},
            "models": MODELS,
            "schemes": ["loso (primary)", "spatial super-block (secondary)"],
            "matching": {"optical_gap_days": MAX_DATE_GAP_DAYS,
                         "s1_gap_days": S1_MAX_GAP_DAYS,
                         "smap_gap_days": SMAP_MAX_GAP_DAYS,
                         "era5_window_days": ERA5_WINDOW_DAYS},
            "thresholds": {"min_dates_per_site": MIN_DATES_PER_SITE,
                           "min_dates_diff": MIN_DATES_DIFF,
                           "min_sites_loso": MIN_SITES_LOSO,
                           "min_rows": MIN_ROWS},
        },
        "diagnostics": {}, "tasks": {},
    }
    smap, era5, crop = load_confounders()
    panels = []
    for site in args.sites:
        panel, diag = build_site_panel(site, smap, era5, crop)
        out["diagnostics"][site] = diag
        if panel is not None and len(panel):
            panels.append(panel)
    panel = (pd.concat(panels, ignore_index=True) if panels
             else pd.DataFrame())
    out["n_panel_rows"] = int(len(panel))

    reasons: list[str] = []
    if len(panel):
        eligible = sorted(panel.groupby("site")["date"].nunique()
                          .loc[lambda s: s >= MIN_DATES_PER_SITE].index)
    else:
        eligible = []
    out["eligible_sites"] = eligible
    elig_panel = panel[panel["site"].isin(eligible)] if len(panel) else panel
    if len(eligible) < MIN_SITES_LOSO:
        reasons.append(
            f"LOSO needs >={MIN_SITES_LOSO} sites with >={MIN_DATES_PER_SITE} "
            f"common-support dates; found {len(eligible)} ({eligible}). "
            "Other sites are still processing (steps 03/04).")
    if len(elig_panel) < MIN_ROWS:
        reasons.append(
            f"pooled common-support rows on eligible sites = "
            f"{len(elig_panel)} < MIN_ROWS={MIN_ROWS}")

    ran_any = False
    if len(elig_panel) >= MIN_ROWS and eligible:
        pan = add_anomaly_target(elig_panel)
        schemes = (["loso", "spatial"] if len(eligible) >= MIN_SITES_LOSO
                   else ["spatial"])
        out["tasks"]["ndvi_anomaly"] = {
            sc: run_cv(pan, "ndvi_anomaly", sc) for sc in schemes}
        ran_any = True
        diff_ok = sorted(pan.groupby("site")["date"].nunique()
                         .loc[lambda s: s >= MIN_DATES_DIFF].index)
        if diff_ok:
            dp = make_diff_panel(pan[pan["site"].isin(diff_ok)])
            if len(dp) >= MIN_ROWS:
                dsc = (["loso", "spatial"] if len(diff_ok) >= MIN_SITES_LOSO
                       else ["spatial"])
                out["tasks"]["d_ndvi"] = {
                    sc: run_cv(dp, "d_ndvi", sc) for sc in dsc}
            else:
                reasons.append(
                    f"first-difference rows = {len(dp)} < {MIN_ROWS}; "
                    "d_ndvi task skipped")
        else:
            reasons.append(
                f"no site has >={MIN_DATES_DIFF} common-support dates; "
                "d_ndvi task skipped")
    out["status"] = "ok" if ran_any else "insufficient_data"
    out["reasons"] = reasons
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(out, f, indent=2)
    print(f"[06] status={out['status']} rows={out['n_panel_rows']} "
          f"eligible={eligible} -> {args.out}")
    for r in reasons:
        print(f"[06] note: {r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
