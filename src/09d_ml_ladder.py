"""Work Package D (revision 2026-12-01, §12) — expanded ML ladder A-H.

NEW script; does NOT modify src/06_ml_benchmark.py or any frozen output.
Extends the pre-specified ladder of src/06 (A-D, LOSO) with:
  E = NISAR+env, G = env only, H = DOY-only seasonal baseline  (POST HOC)
  F = S1+NISAR+env  (identical to src/06 ablation D_full; F is run on the
                     same frame as a machinery check against the frozen
                     results/tables/ml_benchmark.json)
  Temporal holdout sensitivity (POST HOC)
  Primary-track-only frame sensitivity (POST HOC; exact-duplicate audit
  found zero duplicated (site, block, optical-date) keys, so this is a
  track-multiplicity sensitivity, not a literal de-duplication)

Rules inherited from src/06 / docs/ML_MODULE.md, unchanged:
  seed 20261130; ridge alpha=1.0; HGB max_iter=300, lr=0.06,
  max_leaf_nodes=31; median imputation + (ridge) scaling INSIDE sklearn
  Pipelines fitted on training folds only; NO random row-wise CV;
  preprocessing never fitted outside a training fold; no causal reading
  of any importance (none is computed here).

Feature groups (identical columns to src/06):
  S1    = vv_db, vh_db, vv_minus_vh_db, rvi_s1
  NISAR = hh_db, hv_db, hh_minus_hv_db, rvi_nisar
  env   = sm_daily, precip_12d, t2m_mean_12d, rice_share_2023, doy
          (src/06 "confounders" group, renamed env per revision §12)
  H uses doy alone.

Usage:  .venv/bin/python src/09d_ml_ladder.py
Outputs: results/tables/revD_ml_ladder.json, results/tables/revD_ml_ladder.csv
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parent.parent
TABLES = ROOT / "results" / "tables"

_spec = importlib.util.spec_from_file_location(
    "m06", Path(__file__).resolve().parent / "06_ml_benchmark.py")
m06 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m06)

SEED = m06.SEED
FG = m06.FEATURE_GROUPS
ENV = FG["confounders"]  # sm_daily, precip_12d, t2m_mean_12d, rice_share_2023, doy

LADDER = {
    "A_s1": FG["sentinel1"],
    "B_nisar": FG["nisar"],
    "C_s1_nisar": FG["sentinel1"] + FG["nisar"],
    "D_s1_env": FG["sentinel1"] + ENV,
    "E_nisar_env": FG["nisar"] + ENV,
    "F_s1_nisar_env": FG["sentinel1"] + FG["nisar"] + ENV,
    "G_env": list(ENV),
    "H_doy": ["doy"],
}
# src/06 naming for the machinery check: old D_full == new F
PRIMARY_TRACK = {"S0": "129_A", "S1": "129_A", "S2": "007_D",
                 "S3": "129_A", "S4": "129_A"}  # manuscript §2 / Table 1
CONTRASTS = [("C_s1_nisar", "A_s1", "C_minus_A"),
             ("F_s1_nisar_env", "D_s1_env", "F_minus_D"),
             ("D_s1_env", "A_s1", "D_minus_A"),
             ("F_s1_nisar_env", "C_s1_nisar", "F_minus_C"),
             ("C_s1_nisar", "H_doy", "C_minus_H"),
             ("F_s1_nisar_env", "H_doy", "F_minus_H")]
MODELS = ["ridge", "hgb"]


def _fin(x):
    x = float(x)
    return x if np.isfinite(x) else None


def _metrics(y, p):
    return {"rmse": _fin(np.sqrt(mean_squared_error(y, p))),
            "mae": _fin(mean_absolute_error(y, p)),
            "r2": _fin(r2_score(y, p)) if np.ptp(y) > 0 else None}


def evaluate(df, target, splits, steps, label):
    """splits: list of (fold_id, train_idx, test_idx). Returns per-step/
    model fold metrics (incl. per-site test breakdown) + paired contrasts."""
    y = df[target].values
    sites_arr = df["site"].values
    out = {"label": label, "target": target, "steps": {}, "contrasts": {}}
    fold_store = {}  # (step, model) -> {fold: metrics}
    for step in steps:
        cols = LADDER[step]
        X = df[cols]
        for kind in MODELS:
            key = f"{step}|{kind}"
            folds = []
            for fold_id, tr, te in splits:
                t0 = time.time()
                pipe = m06.make_pipeline(kind)
                pipe.fit(X.iloc[tr], y[tr])
                pred = pipe.predict(X.iloc[te])
                met = _metrics(y[te], pred)
                per_site = {}
                for s in sorted(set(sites_arr[te])):
                    msk = sites_arr[te] == s
                    if msk.sum() >= 10:
                        per_site[s] = {"n_test": int(msk.sum()),
                                       **_metrics(y[te][msk], pred[msk])}
                folds.append({"fold": str(fold_id), "n_train": int(len(tr)),
                              "n_test": int(len(te)), **met,
                              "per_site_test": per_site})
                print(f"[{label}] {target} {key} fold={fold_id} "
                      f"rmse={met['rmse']:.4f} r2={met['r2']} "
                      f"({time.time()-t0:.0f}s)", flush=True)
            fold_store[key] = {f["fold"]: f for f in folds}
            entry = {"features": cols, "folds": folds}
            for mname in ("rmse", "mae", "r2"):
                vals = [f[mname] for f in folds if f[mname] is not None]
                entry[f"{mname}_mean"] = _fin(np.mean(vals)) if vals else None
                entry[f"{mname}_sd"] = _fin(np.std(vals)) if vals else None
            out.setdefault("steps", {})[key] = entry
    for hi, lo, lab in CONTRASTS:
        for kind in MODELS:
            kh, kl = f"{hi}|{kind}", f"{lo}|{kind}"
            if kh not in fold_store or kl not in fold_store:
                continue
            common = sorted(set(fold_store[kh]) & set(fold_store[kl]))
            per_fold = []
            for f in common:
                a, b = fold_store[kl][f], fold_store[kh][f]
                per_fold.append({
                    "fold": f,
                    "delta_rmse": _fin(b["rmse"] - a["rmse"]),
                    "delta_mae": _fin(b["mae"] - a["mae"]),
                    "delta_r2": (_fin(b["r2"] - a["r2"])
                                 if a["r2"] is not None and b["r2"] is not None
                                 else None)})
            dr = [p["delta_rmse"] for p in per_fold]
            out["contrasts"][f"{lab}|{kind}"] = {
                "per_fold": per_fold,
                "delta_rmse_mean": _fin(np.mean(dr)) if dr else None,
                "delta_r2_mean": _fin(np.mean(
                    [p["delta_r2"] for p in per_fold
                     if p["delta_r2"] is not None])) if dr else None,
                "n_paired_folds": len(dr)}
    return out


def temporal_splits(df, frac=0.7):
    """One pooled split: per site, first ~70% of matched dates train,
    last ~30% test (site held in). Returns (splits, per-site date info)."""
    idx = np.arange(len(df))
    train_mask = np.zeros(len(df), dtype=bool)
    info = {}
    for s, g in df.groupby("site"):
        dates = sorted(g["date"].unique())
        n_tr = int(np.floor(frac * len(dates)))
        n_tr = min(max(n_tr, 1), len(dates) - 1)
        tr_dates = set(dates[:n_tr])
        info[s] = {"n_dates": len(dates), "n_train_dates": n_tr,
                   "train_dates": sorted(tr_dates),
                   "test_dates": [d for d in dates if d not in tr_dates]}
        train_mask |= ((df["site"] == s)
                       & (df["date"].isin(tr_dates))).values
    return [("temporal_pooled", idx[train_mask], idx[~train_mask])], info


# ------------------------------------------------------------------ audit
def frame_audit(panel, diff_panel):
    a = {"n_rows": int(len(panel)), "per_site": {}}
    key = ["site", "block_id", "optical_date"]
    vc = panel.groupby(key).size()
    a["duplicated_site_block_opticaldate"] = {
        "n_duplicated_rows": int(panel.duplicated(subset=key).sum()),
        "n_keys": int(len(vc)),
        "multiplicity_distribution": {str(k): int(v) for k, v in
                                      vc.value_counts().sort_index().items()}}
    for k2 in (["site", "block_id", "date"], ["site", "block_id", "s1_date"]):
        a[f"duplicated_{'_'.join(k2)}"] = int(panel.duplicated(subset=k2).sum())
    for s, g in panel.groupby("site"):
        a["per_site"][s] = {
            "n_rows": int(len(g)), "n_blocks": int(g["block_id"].nunique()),
            "n_nisar_dates": int(g["date"].nunique()),
            "n_optical_dates_used": int(g["optical_date"].nunique()),
            "n_s1_dates_used": int(g["s1_date"].nunique()),
            "tracks": {t: {"n_dates": int(gg["date"].nunique()),
                           "n_rows": int(len(gg)),
                           "dates": sorted(gg["date"].unique())}
                       for t, gg in g.groupby("track")},
            "optical_dates_shared_across_tracks": int(
                (g.groupby("optical_date")["track"].nunique() > 1).sum()),
            "s1_dates_shared_across_tracks": int(
                (g.groupby("s1_date")["track"].nunique() > 1).sum())}
    # first-difference pairs crossing tracks (geometry mixing)
    p = panel.sort_values(["site", "block_id", "date"])
    tot = cross = 0
    for _, g in p.groupby(["site", "block_id"], sort=False):
        tr = g["track"].values
        if len(tr) > 1:
            tot += len(tr) - 1
            cross += int((tr[1:] != tr[:-1]).sum())
    a["diff_pairs"] = {"n_pairs": int(tot), "n_cross_track": int(cross),
                       "frac_cross_track": _fin(cross / tot) if tot else None,
                       "n_diff_rows": int(len(diff_panel))}
    # spatial-fold date overlap (src/06 secondary scheme, seed as in 06)
    folds = list(m06.spatial_splits(panel))
    ov = []
    all_sd = set(zip(panel["site"], panel["date"]))
    for k, tr, te in folds:
        sd_tr = set(zip(panel["site"].iloc[tr], panel["date"].iloc[tr]))
        sd_te = set(zip(panel["site"].iloc[te], panel["date"].iloc[te]))
        ov.append({"fold": int(k), "n_site_dates_train": len(sd_tr),
                   "n_site_dates_test": len(sd_te),
                   "n_site_dates_overlap": len(sd_tr & sd_te),
                   "n_site_dates_total": len(all_sd),
                   "calendar_dates_overlap": len(
                       set(panel["date"].iloc[tr]) & set(panel["date"].iloc[te]))})
    a["spatial_fold_date_overlap"] = ov
    return a


def main():
    t_start = time.time()
    out = {"module": "09d_ml_ladder (WP-D, revision §12)",
           "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
           "seed": SEED, "status": "running",
           "labelling": {
               "pre_specified": "A-D feature sets and LOSO scheme (src/06)",
               "post_hoc": ["E_nisar_env", "G_env", "H_doy",
                            "temporal holdout", "primary-track-only frame "
                            "sensitivity", "renaming of src/06 D_full to F"]},
           "ladder": LADDER, "models": MODELS,
           "primary_track_per_site": PRIMARY_TRACK}
    smap, era5, crop = m06.load_confounders()
    panels, diags = [], {}
    for s in ["S0", "S1", "S2", "S3", "S4"]:
        p, d = m06.build_site_panel(s, smap, era5, crop)
        diags[s] = d
        if p is not None and len(p):
            panels.append(p)
    panel = pd.concat(panels, ignore_index=True)
    out["src06_diagnostics"] = diags
    pan = m06.add_anomaly_target(panel)
    diff = m06.make_diff_panel(pan)
    out["frame_audit"] = frame_audit(panel, diff)
    print("[09d] frame audit done", flush=True)

    # resume support: per-section checkpoint in the workspace (survives
    # VM restarts, unlike /tmp); sections already present are skipped.
    ckpt_path = TABLES / "revD_ml_ladder_checkpoint.json"
    results = {}
    if ckpt_path.is_file():
        try:
            prev = json.loads(ckpt_path.read_text())
            results = prev.get("results", {})
            out["frame_audit"] = prev.get("frame_audit", out["frame_audit"])
            if "machinery_check_F_vs_frozen_D" in prev:
                out["machinery_check_F_vs_frozen_D"] = prev[
                    "machinery_check_F_vs_frozen_D"]
            print(f"[09d] resuming; sections done: {sorted(results)}",
                  flush=True)
        except Exception as e:
            print(f"[09d] checkpoint unreadable ({e}); starting fresh",
                  flush=True)
            results = {}

    def _ckpt():
        tmp = dict(out)
        tmp["results"] = results
        tmp["status"] = "checkpoint"
        ckpt_path.write_text(json.dumps(tmp, indent=2))

    # 1) LOSO, full frame, full ladder A-H
    if "loso_full_anomaly" not in results:
        results["loso_full_anomaly"] = evaluate(
            pan, "ndvi_anomaly", list(m06.loso_splits(pan)), list(LADDER),
            "loso_full")
        _ckpt()
    if "loso_full_diff" not in results:
        results["loso_full_diff"] = evaluate(
            diff, "d_ndvi", list(m06.loso_splits(diff)), list(LADDER),
            "loso_full")
        _ckpt()
    # machinery check: F (full frame, LOSO) vs frozen src/06 D_full
    if "machinery_check_F_vs_frozen_D" not in out:
        frozen = json.loads((TABLES / "ml_benchmark.json").read_text())
        check = {}
        for task, fres in (("ndvi_anomaly", "loso_full_anomaly"),
                           ("d_ndvi", "loso_full_diff")):
            for kind in MODELS:
                fz = {f["fold"]: f for f in frozen["tasks"][task]["loso"]
                      ["ablations"][f"D_full|{kind}"]["folds"]}
                nw = {f["fold"]: f for f in results[fres]["steps"]
                      [f"F_s1_nisar_env|{kind}"]["folds"]}
                diffs = [abs(nw[k]["rmse"] - fz[k]["rmse"]) for k in fz]
                check[f"{task}|{kind}"] = {
                    "max_abs_rmse_diff_vs_frozen_D": _fin(max(diffs)),
                    "frozen_rmse_mean": frozen["tasks"][task]["loso"]
                    ["ablations"][f"D_full|{kind}"]["rmse_mean"],
                    "newF_rmse_mean": results[fres]["steps"]
                    [f"F_s1_nisar_env|{kind}"]["rmse_mean"]}
        out["machinery_check_F_vs_frozen_D"] = check
        _ckpt()
    print("[09d] machinery check:", out["machinery_check_F_vs_frozen_D"],
          flush=True)
    # 2) Primary-track-only frame sensitivity, LOSO, key steps only
    dedup = pan[pan.apply(lambda r: r["track"] == PRIMARY_TRACK[r["site"]],
                          axis=1)].copy()
    dedup = m06.add_anomaly_target(
        dedup.drop(columns=["ndvi_anomaly"]))
    ddiff = m06.make_diff_panel(dedup)
    out["dedup_frame"] = {"n_rows": int(len(dedup)),
                          "n_diff_rows": int(len(ddiff)),
                          "note": "exact-duplicate count is zero (see "
                                  "frame_audit); this is a primary-track-"
                                  "only track-multiplicity sensitivity"}
    steps_key = ["A_s1", "C_s1_nisar", "D_s1_env", "F_s1_nisar_env"]
    if "loso_primarytrack_anomaly" not in results:
        results["loso_primarytrack_anomaly"] = evaluate(
            dedup, "ndvi_anomaly", list(m06.loso_splits(dedup)), steps_key,
            "loso_primarytrack")
        _ckpt()
    if "loso_primarytrack_diff" not in results:
        results["loso_primarytrack_diff"] = evaluate(
            ddiff, "d_ndvi", list(m06.loso_splits(ddiff)), steps_key,
            "loso_primarytrack")
        _ckpt()
    # 3) Temporal holdout (post hoc), steps A,C,D,F,H
    steps_t = ["A_s1", "C_s1_nisar", "D_s1_env", "F_s1_nisar_env", "H_doy"]
    ts, info = temporal_splits(pan)
    out["temporal_split_dates_anomaly"] = info
    if "temporal_anomaly" not in results:
        results["temporal_anomaly"] = evaluate(
            pan, "ndvi_anomaly", ts, steps_t, "temporal")
        _ckpt()
    tsd, infod = temporal_splits(diff)
    out["temporal_split_dates_diff"] = infod
    if "temporal_diff" not in results:
        results["temporal_diff"] = evaluate(
            diff, "d_ndvi", tsd, steps_t, "temporal")
        _ckpt()
    out["results"] = results
    out["status"] = "ok"
    out["runtime_s"] = _fin(time.time() - t_start)
    TABLES.mkdir(parents=True, exist_ok=True)
    (TABLES / "revD_ml_ladder.json").write_text(json.dumps(out, indent=2))
    # flat CSV of headline contrasts (per paired fold)
    rows = []
    for scheme, res in results.items():
        for cname, c in res["contrasts"].items():
            lab, kind = cname.split("|")
            for pf in c["per_fold"]:
                rows.append({"scheme": scheme, "target": res["target"],
                             "model": kind, "contrast": lab,
                             "fold": pf["fold"],
                             "delta_rmse": pf["delta_rmse"],
                             "delta_mae": pf["delta_mae"],
                             "delta_r2": pf["delta_r2"]})
    pd.DataFrame(rows).to_csv(TABLES / "revD_ml_ladder.csv", index=False)
    ckpt_path.unlink(missing_ok=True)
    print(f"[09d] done in {out['runtime_s']:.0f}s -> "
          f"{TABLES / 'revD_ml_ladder.json'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
