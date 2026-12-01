"""Combine the extended M4 ladder bootstrap chunks (POST HOC).

Reads results/bootstrap_ext/att_<scope>_c<k>.csv in chunk-index
order, concatenates the successful attenuation replicates, and writes:

  results/tables/revB_ladder_bootstrap_convergence.csv
  results/tables/revB_ladder_bootstrap_convergence.json

with, per scope: chunk seeds and replicate accounting, the final
percentile 95% CI, and CI-width checkpoints computed on the first
100/200/300/500/1000 successful replicates of the combined sequence
(plus the final count), so convergence is demonstrated from the
recorded distribution itself. The JSON also stores the combined
attenuation arrays (6 dp) so any interval can be re-derived exactly.

The estimand, resampling unit (2 km super-blocks), model pair
(M0 vs M4) and fit code are those of src/09b_statistics.py section 4;
only the replicate count and seed-offset chunk parallelism differ
(chunk k seed = 7 + 1009*k; chunk 0 = the original seed 7). S4 is not
run: its attenuation ratio is non-interpretable at any replicate
count (near-zero unadjusted HH coefficient); its behaviour is
documented by the original 71-replicate run in revB_statistics.json.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT / "results" / "bootstrap_ext"
RES = ROOT / "results" / "tables"
SCOPES = ["S0", "S1", "S2", "S3", "pooled"]
CHECKPOINTS = [100, 200, 300, 500, 1000]


def ci_of(vals):
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return [float(lo), float(hi)], float(hi - lo)


def main():
    out = {"label": "POST HOC sensitivity (not in frozen Analysis "
                    "Plan v2.0)",
           "estimand": "M4 full-ladder HH attenuation, 2 km super-"
                       "block bootstrap; identical to "
                       "src/09b_statistics.py section 4 except "
                       "replicate count and seed-offset chunking",
           "chunking": "chunk k seed = 7 + 1009*k; chunks combined "
                       "in index order",
           "restart_note": "A VM service restart killed the first "
                           "supervisor mid-run; partial chunks (S0 "
                           "c2: 123, S2 c2: 96, S3 c2: 49, pooled c2: "
                           "33 successful replicates) were closed at "
                           "their achieved counts (zero failed "
                           "replicates throughout, so counts are "
                           "exact) and the remainders were run as "
                           "top-up chunks with the next seed indices. "
                           "See logs/bootstrap_ext/RESTART_NOTE.txt.",
           "scopes": {}}
    rows = []
    for scope in SCOPES:
        atts, chunks = [], []
        k = 0
        while True:
            att_p = EXT / f"att_{scope}_c{k}.csv"
            meta_p = EXT / f"meta_{scope}_c{k}.json"
            if not att_p.exists():
                break
            vals = [float(r["attenuation"]) for r in
                    csv.DictReader(open(att_p))]
            meta = json.loads(meta_p.read_text()) \
                if meta_p.exists() else {}
            chunks.append({"chunk": k, "seed": meta.get("seed"),
                           "reps_attempted": meta.get("reps_attempted"),
                           "n_ok": len(vals),
                           "status": meta.get("status")})
            atts.extend(vals)
            k += 1
        atts = np.array(atts)
        final_ci, final_w = ci_of(atts) if len(atts) >= 10 \
            else (None, None)
        cps = {}
        for cp in CHECKPOINTS:
            if len(atts) >= cp:
                c, w = ci_of(atts[:cp])
                cps[str(cp)] = {"n": cp, "ci": c, "ci_width": w}
        entry = {
            "chunks": chunks,
            "reps_attempted_total": sum(
                c["reps_attempted"] or 0 for c in chunks),
            "n_ok": int(len(atts)),
            "attenuation_M4_hh_bootstrap_95ci": final_ci,
            "ci_width_final": final_w,
            "checkpoints": cps,
            "attenuations": [round(float(a), 6) for a in atts]}
        out["scopes"][scope] = entry
        row = {"scope": scope, "n_ok": int(len(atts)),
               "reps_attempted": entry["reps_attempted_total"],
               "ci_lo": final_ci[0] if final_ci else None,
               "ci_hi": final_ci[1] if final_ci else None,
               "ci_width_final": final_w}
        for cp in CHECKPOINTS:
            row[f"width_at_{cp}"] = cps.get(str(cp), {}).get("ci_width")
        rows.append(row)
        print(scope, "n_ok=", len(atts), "CI=", final_ci, flush=True)
    with open(RES / "revB_ladder_bootstrap_convergence.json", "w") as f:
        json.dump(out, f, indent=1)
    with open(RES / "revB_ladder_bootstrap_convergence.csv", "w",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("written revB_ladder_bootstrap_convergence.{csv,json}")


if __name__ == "__main__":
    main()
