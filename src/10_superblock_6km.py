"""6 km super-block sensitivity for the E1 site medians — POST HOC.

Inference-fix run (2026-12-01): extends the revision's super-block
sensitivity (src/09b_statistics.py section 1b, 1/2/4 km at 2,000
replicates, seed 20261130) to 6 km super-blocks (12 x 12 blocks of
500 m), the upper end of the semivariogram practical range (4-6 km).
Identical machinery (sb_median_ci imported from 09b): only the
resampling unit changes.

A site x variable is computed only where the number of distinct
6 km super-blocks containing panel blocks is >= MIN_SUPERBLOCKS (10):
below that, a percentile interval over so few resampling units is
discreteness-dominated and is NOT computed; the row records the
count and the reason instead. Outputs (NEW files only):
  results/tables/revB_superblock_6km.csv / .json
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
_spec = importlib.util.spec_from_file_location(
    "stats09b", Path(__file__).resolve().parent / "09b_statistics.py")
p09 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p09)

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results" / "tables"
SB_BLOCKS = 12          # 12 x 12 blocks of 500 m = 6 km super-blocks
MIN_SUPERBLOCKS = 10    # defensibility threshold on resampling units
REPS = 2000
SEED = p09.RNG_SEED     # 20261130, as in the 1/2/4 km sensitivity


def n_superblocks(bids: np.ndarray) -> int:
    sb = (bids // 40 // SB_BLOCKS) * 100 + (bids % 40 // SB_BLOCKS)
    return int(len(np.unique(sb)))


def main():
    panels = p09.load_panels()
    rows = []
    for site in p09.SITES:
        for var in p09.VARS:
            rdf = p09.fast_per_block_rho(panels[site], var) \
                .dropna(subset=["rho"])
            bids = rdf["block_id"].to_numpy()
            rhos = rdf["rho"].to_numpy()
            nsb = n_superblocks(bids)
            row = {"site": site, "variable": var, "superblock_km": 6,
                   "n_blocks": int(len(rdf)), "n_superblocks": nsb,
                   "threshold_min_superblocks": MIN_SUPERBLOCKS,
                   "median_rho": float(np.median(rhos)),
                   "replicates": REPS, "seed": SEED}
            if nsb >= MIN_SUPERBLOCKS:
                lo, hi, width = p09.sb_median_ci(rhos, bids, SB_BLOCKS,
                                                 reps=REPS, seed=SEED)
                row.update({"computed": True, "ci_lo": lo, "ci_hi": hi,
                            "ci_width": width, "note": ""})
            else:
                row.update({"computed": False, "ci_lo": None,
                            "ci_hi": None, "ci_width": None,
                            "note": f"not computed: only {nsb} distinct "
                                    f"6 km super-blocks (< "
                                    f"{MIN_SUPERBLOCKS}); interval "
                                    f"would be discreteness-dominated"})
            rows.append(row)
            print(row, flush=True)
    pd.DataFrame(rows).to_csv(RESULTS / "revB_superblock_6km.csv",
                              index=False)
    with open(RESULTS / "revB_superblock_6km.json", "w") as f:
        json.dump({
            "label": p09.POSTHOC,
            "method": "E1 site-median bootstrap, 6 km super-blocks "
                      "(12x12 blocks), 2,000 replicates, seed 20261130; "
                      "machinery identical to revB_superblock_sens.csv "
                      "(src/09b_statistics.py sb_median_ci)",
            "threshold": f"computed only where distinct super-blocks "
                         f">= {MIN_SUPERBLOCKS}",
            "rows": rows}, f, indent=1)
    print("written revB_superblock_6km.{csv,json}")


if __name__ == "__main__":
    main()
