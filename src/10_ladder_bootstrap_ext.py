"""Extended bootstrap for the full-ladder (M4) HH attenuation — POST HOC.

Inference-fix run (2026-12-01, approved by Mohamed): the revision's
WP-B bootstrap (src/09b_statistics.py, section 4) was time-boxed at
24 pooled / 60-202 per-site replicates because one replicate is two
MixedLM fits. This script reruns THE SAME bootstrap — identical
estimand, identical resampling unit (2 km super-blocks), identical
model pair (M0 unadjusted vs M4 full ladder), identical fit code
(fit_mixedlm_spec and LADDER imported from 09b) — with many more
replicates, parallelised over seed-offset chunks.

Chunking: chunk k of a scope uses seed 7 + 1009*k (chunk 0 therefore
reproduces the exact stream start of the original run, whose seed was
7, the frozen D2 bootstrap seed). Each chunk writes its successful
attenuation values, in order, to its own CSV; the combiner
(src/10b_combine_ladder_bootstrap.py) concatenates chunks in index
order and computes percentile intervals and CI-width checkpoints on
the combined sequence. Only the replicate count and the parallelism
differ from the original run.

Usage:
  python src/10_ladder_bootstrap_ext.py --scope S0 --chunk 0 \
      --reps 150 --seed 7 --outdir results/bootstrap_ext
Resumable: if the chunk CSV/meta already exist, the RNG stream is
fast-forwarded by replaying the recorded number of choice draws, and
the run continues where it stopped.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
_spec = importlib.util.spec_from_file_location(
    "stats09b", Path(__file__).resolve().parent / "09b_statistics.py")
p09 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p09)

ROOT = Path(__file__).resolve().parent.parent
SITES = p09.SITES
LADDER = p09.LADDER
fit_mixedlm_spec = p09.fit_mixedlm_spec


def build_scopes():
    panels = p09.load_panels()
    for site in SITES:
        panels[site] = panels[site].copy()
        panels[site]["block_key"] = site + ":" + panels[site][
            "block_id"].astype(str)
    concat = pd.concat([panels[s] for s in SITES], ignore_index=True)
    scopes = {s: panels[s] for s in SITES}
    scopes["pooled"] = concat
    return scopes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scope", required=True)
    ap.add_argument("--chunk", type=int, required=True)
    ap.add_argument("--reps", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--max-seconds", type=float, default=21600)
    args = ap.parse_args()

    outdir = ROOT / args.outdir
    outdir.mkdir(parents=True, exist_ok=True)
    att_path = outdir / f"att_{args.scope}_c{args.chunk}.csv"
    meta_path = outdir / f"meta_{args.scope}_c{args.chunk}.json"

    t0 = time.time()

    def log(msg):
        print(f"[{time.time()-t0:8.1f}s] {args.scope} c{args.chunk}: "
              f"{msg}", flush=True)

    scopes = build_scopes()
    df = scopes[args.scope].copy()
    pooled_flag = args.scope == "pooled"
    df["sb"] = [(b // 40) // 4 * 100 + (b % 40) // 4
                for b in df["block_id"]]
    if pooled_flag:
        df["sb_key"] = df["site"] + ":" + df["sb"].astype(str)
    else:
        df["sb_key"] = df["sb"].astype(str)
    groups = {k: g for k, g in df.groupby("sb_key")}
    keys = list(groups)
    terms_full = [t for t in LADDER[-1][1]
                  if df[t.split(":")[0]].std(skipna=True) > 1e-6]
    log(f"panel rows={len(df)} superblocks={len(keys)} "
        f"terms_full={terms_full}")

    # ---- resume state
    reps_done = 0
    n_ok = 0
    if att_path.exists() and meta_path.exists():
        meta_prev = json.loads(meta_path.read_text())
        if meta_prev.get("status") == "done" and \
                meta_prev.get("reps_attempted", 0) >= args.reps:
            log("already done; exiting")
            return
        reps_done = int(meta_prev.get("reps_attempted", 0))
        n_ok = sum(1 for _ in open(att_path)) - 1  # minus header
        log(f"resuming at rep {reps_done} ({n_ok} ok)")

    rng = np.random.default_rng(args.seed)
    for _ in range(reps_done):  # fast-forward the stream
        rng.choice(keys, size=len(keys), replace=True)

    def write_meta(status):
        meta_path.write_text(json.dumps({
            "scope": args.scope, "chunk": args.chunk,
            "seed": args.seed, "reps_target": args.reps,
            "reps_attempted": reps_done, "n_ok": n_ok,
            "elapsed_s": round(time.time() - t0, 1),
            "status": status}, indent=1))

    new_file = not att_path.exists()
    fh = open(att_path, "a")
    if new_file:
        fh.write("rep_attempted,attenuation\n")
        fh.flush()

    while reps_done < args.reps and time.time() - t0 < args.max_seconds:
        pick = rng.choice(keys, size=len(keys), replace=True)
        parts = []
        for j, k in enumerate(pick):
            g = groups[k].copy()
            g["block_key"] = g["block_key"] + f"#{j}"
            parts.append(g)
        boot = pd.concat(parts)
        mb, _ = fit_mixedlm_spec(boot, [], pooled=pooled_flag)
        ma, _ = fit_mixedlm_spec(boot, terms_full, pooled=pooled_flag)
        reps_done += 1
        if mb is not None and ma is not None \
                and abs(mb.params["hh_db"]) > 1e-12:
            att = float((mb.params["hh_db"] - ma.params["hh_db"])
                        / mb.params["hh_db"])
            fh.write(f"{reps_done},{att!r}\n")
            fh.flush()
            n_ok += 1
        if reps_done % 5 == 0 or reps_done == args.reps:
            write_meta("running")
            log(f"rep {reps_done}/{args.reps} ({n_ok} ok)")
    fh.close()
    write_meta("done" if reps_done >= args.reps else "time_capped")
    log(f"FINISHED reps_attempted={reps_done} n_ok={n_ok}")


if __name__ == "__main__":
    main()
