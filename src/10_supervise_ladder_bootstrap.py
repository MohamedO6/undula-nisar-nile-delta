"""Supervisor for the extended M4 ladder bootstrap (POST HOC).

Runs the chunk jobs of src/10_ladder_bootstrap_ext.py with bounded
concurrency (default 5 workers on this 4-core VM), interleaved across
scopes so every scope accumulates replicates in parallel. Each worker
is a separate process with BLAS threading pinned to 1; per-job logs go
to logs/bootstrap_ext/<scope>_c<chunk>.log. Launch detached:

  nohup .venv/bin/python src/10_supervise_ladder_bootstrap.py \
      > logs/bootstrap_ext/supervisor.out 2>&1 &

Job plan (targets include margin over the 500-replicate requirement;
chunk k seed = 7 + 1009*k, chunk 0 = the original run's seed 7):
  S0: 4 chunks x 150 | S1: 2 chunks x 300 | S2: 4 chunks x 150
  S3: 4 chunks x 150 | pooled: 8 chunks x 75     (600 per scope)
S4 is deliberately excluded: its attenuation ratio is non-interpretable
at any replicate count (near-zero unadjusted HH coefficient).
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = ROOT / ".venv" / "bin" / "python"
WORKER = ROOT / "src" / "10_ladder_bootstrap_ext.py"
OUTDIR = "results/bootstrap_ext"
LOGDIR = ROOT / "logs" / "bootstrap_ext"
CONCURRENCY = 5
MAX_SECONDS = "21600"

PLAN = {  # scope: (n_chunks, reps_per_chunk)
    "S0": (4, 150), "S1": (2, 300), "S2": (4, 150),
    "S3": (4, 150), "pooled": (8, 75),
}


def jobs():
    out = []
    max_chunks = max(n for n, _ in PLAN.values())
    for k in range(max_chunks):
        for scope in ("pooled", "S0", "S2", "S3", "S1"):
            n, reps = PLAN[scope]
            if k < n:
                out.append((scope, k, reps, 7 + 1009 * k))
    return out


def progress():
    tot = {}
    d = ROOT / OUTDIR
    for scope in PLAN:
        n_ok = 0
        for meta in d.glob(f"meta_{scope}_c*.json"):
            try:
                n_ok += json.loads(meta.read_text()).get("n_ok", 0)
            except Exception:  # noqa: BLE001
                pass
        tot[scope] = n_ok
    return tot


def main():
    LOGDIR.mkdir(parents=True, exist_ok=True)
    env = {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
           "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1",
           "PATH": "/usr/local/bin:/usr/bin:/bin"}
    queue = jobs()
    running = {}
    t0 = time.time()
    print(f"supervisor start: {len(queue)} jobs, "
          f"concurrency {CONCURRENCY}", flush=True)
    while queue or running:
        while queue and len(running) < CONCURRENCY:
            scope, k, reps, seed = queue.pop(0)
            logf = open(LOGDIR / f"{scope}_c{k}.log", "a")
            p = subprocess.Popen(
                [str(PY), str(WORKER), "--scope", scope,
                 "--chunk", str(k), "--reps", str(reps),
                 "--seed", str(seed), "--outdir", OUTDIR,
                 "--max-seconds", MAX_SECONDS],
                cwd=ROOT, env=env, stdout=logf, stderr=subprocess.STDOUT)
            running[p.pid] = (scope, k, p)
            print(f"[{time.time()-t0:7.0f}s] launched {scope} c{k} "
                  f"(reps {reps}, seed {seed})", flush=True)
        time.sleep(30)
        done = [pid for pid, (_, _, p) in running.items()
                if p.poll() is not None]
        for pid in done:
            scope, k, p = running.pop(pid)
            print(f"[{time.time()-t0:7.0f}s] finished {scope} c{k} "
                  f"rc={p.returncode}; progress={progress()}",
                  flush=True)
    print(f"ALL DONE in {time.time()-t0:.0f}s; final={progress()}",
          flush=True)


if __name__ == "__main__":
    sys.exit(main())
