"""Step 08 — reviewer-hardening round 2 SENSITIVITY computations.

Post-freeze sensitivity analyses requested by the round-1 adversarial
review (docs/DRAFT_REVIEW_ROUND1.md, deferred items 1-3). Everything
here is a SENSITIVITY analysis under the design pre-specified in
docs/SITES_AND_DESIGN.md (block sizes 250 m / 1 km / 2 km) or an exact
recomputation from frozen summaries. Nothing here is confirmatory,
nothing alters a headline estimand, and no existing results file is
modified: this step writes NEW files only.

Outputs (results/tables/):
- loso_pooled_influence.csv / .json — leave-one-site-out
  DerSimonian-Laird pooled E1 and double-anomaly E1, recomputed with
  the identical dl_meta machinery of step 05c from the per-site
  Fisher-z estimates stored in pooled_panel.json.
- matching_gaps.csv / matching_gaps_summary.json — per-site NISAR
  primary-track date matching under the frozen +/-4-day rule
  (step 05 match_dates, replicated exactly), with the |gap|
  distribution and unmatched-date reasons.
- blocksize_sensitivity.csv / .json — E1 at 1 km and 2 km block
  sizes, where block medians are approximated by medians of
  constituent 500 m block medians (labelled as such in every row);
  the 500 m confirmatory rows are copied from the frozen audit
  files for comparison. Exact 250 m medians are NOT computable from
  the retained products (see the note in the JSON companion).
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))


def _load(name: str, fname: str):
    spec = importlib.util.spec_from_file_location(
        name, Path(__file__).resolve().parent / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


p05c = _load("pooled05c", "05c_pooled_analysis.py")
p05b = p05c.p05b
p05 = p05c.p05

DERIVED = p05.DERIVED
RESULTS = p05.TABLES
SITES = ["S0", "S1", "S2", "S3", "S4"]
VARIABLES = ("hv_db", "hh_db", "rvi")
BLOCKS_PER_SIDE = 40

COARSE_METHOD = ("block medians approximated by medians of constituent "
                 "500 m block medians")


# ------------------------------------------------------------- LOSO
def loso_influence() -> tuple[pd.DataFrame, dict]:
    """Leave-one-site-out DL meta-analysis from the per-site Fisher-z
    estimates stored in pooled_panel.json. The no-drop recomputation
    is returned in the companion dict as a machinery check."""
    pp = json.loads((RESULTS / "pooled_panel.json").read_text())
    rows = []
    checks = {}
    for est_key, est_label in (("pooled_E1_meta", "E1"),
                               ("pooled_E1_double_anomaly_meta",
                                "E1_double_anomaly")):
        for col in VARIABLES:
            stored = pp[est_key][col]
            per_site = stored["per_site_z"]  # {site: [mu_z, se_z]}
            est_all = [(s, per_site[s][0], per_site[s][1]) for s in SITES]
            full = p05c.dl_meta(est_all)
            checks[f"{est_label}:{col}"] = {
                "stored_pooled_rho": stored["pooled_rho"],
                "recomputed_pooled_rho": full["pooled_rho"],
                "abs_diff": abs(stored["pooled_rho"]
                                - full["pooled_rho"])}
            for dropped in SITES:
                est = [e for e in est_all if e[0] != dropped]
                m = p05c.dl_meta(est)
                rows.append({
                    "estimand": est_label, "variable": col,
                    "dropped_site": dropped, "k_sites": m["k_sites"],
                    "pooled_rho": m["pooled_rho"],
                    "ci_lo": m["pooled_95ci"][0],
                    "ci_hi": m["pooled_95ci"][1],
                    "tau2_fisher_z": m["tau2_fisher_z"], "I2": m["I2"],
                    "cochran_Q": m["cochran_Q"]})
    df = pd.DataFrame(rows)
    companion = {
        "method": ("DerSimonian-Laird random-effects meta-analysis on "
                   "the Fisher-z scale (step 05c dl_meta, unchanged), "
                   "applied to the per-site estimates stored in "
                   "pooled_panel.json with one site removed at a time. "
                   "Sensitivity analysis; the confirmatory pooled "
                   "estimates are those of pooled_panel.json."),
        "full_pool_machinery_check": checks,
        "max_abs_diff_full_pool": max(
            c["abs_diff"] for c in checks.values()),
        "rows": json.loads(df.to_json(orient="records"))}
    return df, companion


# --------------------------------------------------- matching gaps
def matching_gaps() -> tuple[pd.DataFrame, dict]:
    """Per-site primary-track date matching under the frozen rule,
    replicated with step 05's match_dates over the site's full NISAR
    date set (exactly as build_panel does), then restricted to the
    frozen primary track."""
    detail_rows = []
    summary: dict = {"method": (
        "Radar dates matched to the nearest unused optical date within "
        "+/-4 days by step 05 match_dates over all NISAR dates of the "
        "site (the build_panel procedure), then restricted to the "
        "frozen primary track. Optical dates are the dates retained "
        "in data/derived/per_block_optical_<site>.csv after step-02 "
        "processing; dates removed upstream never enter matching. "
        "Sensitivity/documentation table; the confirmatory panels are "
        "unchanged."), "sites": {}}
    for site in SITES:
        nis = pd.read_csv(DERIVED / f"per_block_nisar_{site}.csv")
        opt = pd.read_csv(DERIVED / f"per_block_optical_{site}.csv")
        pairs = p05.match_dates(nis["date"].unique(), opt["date"].unique())
        opt_dates = sorted(opt["date"].unique())
        track = p05b.PRIMARY_TRACK[site]
        prim_dates = sorted(
            nis.loc[nis["track"] == track, "date"].unique())
        site_rows = []
        for d in prim_dates:
            rd = dt.date.fromisoformat(d)
            if d in pairs:
                od = dt.date.fromisoformat(pairs[d])
                gap = (od - rd).days
                site_rows.append({
                    "site": site, "primary_track": track,
                    "radar_date": d, "matched": True,
                    "optical_date": pairs[d], "gap_days": gap,
                    "abs_gap_days": abs(gap), "unmatched_reason": ""})
            else:
                cands = [o for o in opt_dates
                         if abs((dt.date.fromisoformat(o) - rd).days)
                         <= p05.MAX_DATE_GAP_DAYS]
                reason = ("no_optical_date_within_pm4d" if not cands
                          else "optical_dates_within_pm4d_all_assigned_"
                               "to_other_radar_dates")
                site_rows.append({
                    "site": site, "primary_track": track,
                    "radar_date": d, "matched": False,
                    "optical_date": "", "gap_days": "",
                    "abs_gap_days": "", "unmatched_reason": reason})
        detail_rows.extend(site_rows)
        sdf = pd.DataFrame(site_rows)
        matched = sdf[sdf["matched"]]
        abs_gaps = matched["abs_gap_days"].astype(float)
        audit = json.loads(
            (RESULTS / f"panel_audit_{site}.json").read_text())
        summary["sites"][site] = {
            "primary_track": track,
            "n_primary_track_dates": int(len(prim_dates)),
            "n_matched": int(len(matched)),
            "n_unmatched": int(len(sdf) - len(matched)),
            "unmatched_reasons": (sdf.loc[~sdf["matched"],
                                          "unmatched_reason"]
                                  .value_counts().to_dict()),
            "n_optical_dates_available": int(len(opt_dates)),
            "n_radar_dates_all_tracks": int(nis["date"].nunique()),
            "n_matched_all_tracks": int(len(pairs)),
            "abs_gap_days": {
                "min": float(abs_gaps.min()) if len(abs_gaps) else None,
                "median": float(abs_gaps.median()) if len(abs_gaps)
                else None,
                "mean": float(abs_gaps.mean()) if len(abs_gaps)
                else None,
                "max": float(abs_gaps.max()) if len(abs_gaps) else None,
                "counts_by_abs_gap": {str(int(k)): int(v) for k, v in
                                      abs_gaps.value_counts()
                                      .sort_index().items()}},
            "panel_dates_primary_in_audit": audit[
                "analysis_set_flow"]["dates_primary"],
            "matches_audit_dates_primary": bool(
                audit["analysis_set_flow"]["dates_primary"]
                == len(matched))}
    return pd.DataFrame(detail_rows), summary


# ------------------------------------------------- block-size E1
def aggregate_panel(panel: pd.DataFrame, k: int) -> pd.DataFrame:
    """Aggregate a 500 m primary panel to k x k coarse blocks.

    Coarse block-date values are medians of the constituent 500 m
    block medians available on that date. A coarse block enters if at
    least half of its k x k constituent 500 m blocks are crop-panel
    blocks; a coarse block-date is computed when at least half of
    the coarse block's panel constituents contribute."""
    p = panel.copy()
    grow = (p["block_id"] // BLOCKS_PER_SIDE) // k
    gcol = (p["block_id"] % BLOCKS_PER_SIDE) // k
    p["coarse_id"] = grow * (BLOCKS_PER_SIDE // k) + gcol
    constituents = p.groupby("coarse_id")["block_id"].nunique()
    keep = constituents[constituents >= (k * k) // 2].index
    p = p[p["coarse_id"].isin(keep)]
    agg = (p.groupby(["coarse_id", "date_radar"])
            .agg(hv_db=("hv_db", "median"), hh_db=("hh_db", "median"),
                 rvi=("rvi", "median"), ndvi=("ndvi", "median"),
                 n_present=("block_id", "nunique"))
            .reset_index())
    agg["n_constituents"] = agg["coarse_id"].map(constituents)
    agg = agg[agg["n_present"] * 2 >= agg["n_constituents"]]
    agg = agg.rename(columns={"coarse_id": "block_id"})
    return agg


def blocksize_sensitivity() -> tuple[pd.DataFrame, dict]:
    rows = []
    notes: dict = {
        "method": (
            "Sensitivity analysis (not confirmatory). Coarse panels "
            "are built from each site's frozen 500 m primary crop "
            "panel: a coarse block-date value is the median of the "
            "constituent 500 m block medians available on that date "
            "(" + COARSE_METHOD + "). A coarse block enters when at "
            "least half of its constituent 500 m blocks are in the "
            "crop panel (≥2 of 4 at 1 km; ≥8 of 16 at 2 km), and a "
            "coarse block-date is computed when at least half of the "
            "coarse block's panel constituents contribute. E1 then "
            "uses the identical per-block Spearman (≥4 dates) and "
            "Fisher-z random-effects summary as the confirmatory "
            "pipeline (steps 05/05b)."),
        "m250": (
            "Exact 250 m block medians are not computable from the "
            "retained products: step 04 streamed the NISAR GCOV "
            "rasters and retained only 500 m block medians "
            "(data/derived/per_block_nisar_<site>.csv), and step 02 "
            "likewise retained only 500 m optical block medians; no "
            "per-pixel backscatter or NDVI rasters are stored. A "
            "250 m median cannot be recovered from a 500 m median, "
            "so the 250 m scale is reported as not computable from "
            "retained products rather than approximated."),
        "sites": {}}
    for site in SITES:
        audit = json.loads(
            (RESULTS / f"panel_audit_{site}.json").read_text())
        for col in VARIABLES:
            ref = audit[f"E1_{col}"]
            rows.append({
                "site": site, "block_size_m": 500,
                "method": "frozen confirmatory result "
                          "(panel_audit_<site>.json)",
                "n_blocks_aggregated": ref["n_blocks"],
                "variable": col, "n_blocks": ref["n_blocks"],
                "median_rho": ref["median_rho"],
                "random_effects_rho": ref["random_effects_rho"],
                "ci_lo": ref["random_effects_95ci"][0],
                "ci_hi": ref["random_effects_95ci"][1]})
        prim, _flow = p05b.primary_panel(site, "nisar")
        site_notes = {}
        for k, size in ((2, 1000), (4, 2000)):
            agg = aggregate_panel(prim, k)
            n_agg = int(agg["block_id"].nunique())
            site_notes[f"n_coarse_blocks_{size}m"] = n_agg
            agg["site"] = site
            for col in VARIABLES:
                rdf = p05.per_block_rho(agg, col, min_dates=4)
                summ = p05b.summarise_rdf(rdf)
                rows.append({
                    "site": site, "block_size_m": size,
                    "method": COARSE_METHOD,
                    "n_blocks_aggregated": n_agg,
                    "variable": col,
                    "n_blocks": summ.get("n_blocks"),
                    "median_rho": summ.get("median_rho"),
                    "random_effects_rho": summ.get(
                        "random_effects_rho"),
                    "ci_lo": (summ.get("random_effects_95ci") or
                              [None, None])[0],
                    "ci_hi": (summ.get("random_effects_95ci") or
                              [None, None])[1]})
        notes["sites"][site] = site_notes
    return pd.DataFrame(rows), notes


# ---------------------------------------------------------------- main
def run() -> dict:
    loso_df, loso_json = loso_influence()
    loso_df.to_csv(RESULTS / "loso_pooled_influence.csv", index=False)
    with open(RESULTS / "loso_pooled_influence.json", "w") as f:
        json.dump(loso_json, f, indent=1)

    gaps_df, gaps_json = matching_gaps()
    gaps_df.to_csv(RESULTS / "matching_gaps.csv", index=False)
    with open(RESULTS / "matching_gaps_summary.json", "w") as f:
        json.dump(gaps_json, f, indent=1)

    bs_df, bs_json = blocksize_sensitivity()
    bs_df.to_csv(RESULTS / "blocksize_sensitivity.csv", index=False)
    with open(RESULTS / "blocksize_sensitivity.json", "w") as f:
        json.dump(bs_json, f, indent=1)

    return {"loso_max_abs_diff_full_pool":
            loso_json["max_abs_diff_full_pool"],
            "matching": {s: v for s, v in gaps_json["sites"].items()},
            "blocksize_rows": len(bs_df)}


def main() -> None:
    print(json.dumps(run(), indent=1, default=str))


if __name__ == "__main__":
    main()
