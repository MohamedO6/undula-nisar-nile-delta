"""Top-up supervisor for the extended M4 ladder bootstrap (POST HOC).

The original supervisor (src/10_supervise_ladder_bootstrap.py) was
killed by a VM service restart at ~4441 s. Completed chunks and the
replicates flushed by partial chunks survive in results/bootstrap_ext
(see logs/bootstrap_ext/RESTART_NOTE.txt); partial chunks were closed
at their achieved counts. This supervisor runs only the remaining
replicates, as new chunk indices with the next seeds (7 + 1009*k), so
every scope still totals 600 successful replicates:

  S0 c3 x177 (423 done) | S2 c3 x204 (396 done) | S3 c3 x251 (349)
  pooled c3-c6 x75, c7 x117 (183 done)           | S1 complete (600)

Launch detached:
  setsid nohup .venv/bin/python \
      src/10_supervise_ladder_bootstrap_topup.py \
      > logs/bootstrap_ext/supervisor_topup.out 2>&1 &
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

JOBS = [  # (scope, chunk, reps, seed) — interleaved, pooled first
    ("pooled", 3, 75, 3034), ("S3", 3, 251, 3034),
    ("S2", 3, 204, 3034), ("S0", 3, 177, 3034),
    ("pooled", 4, 75, 4043), ("pooled", 5, 75, 5052),
    ("pooled", 6, 75, 6061), ("pooled", 7, 117, 7070),
]


def progress():
    tot = {}
    d = ROOT / OUTDIR
    for scope in ("S0", "S1", "S2", "S3", "pooled"):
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
    queue = list(JOBS)
    running = {}
    t0 = time.time()
    print(f"topup supervisor start: {len(queue)} jobs; "
          f"progress={progress()}", flush=True)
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
