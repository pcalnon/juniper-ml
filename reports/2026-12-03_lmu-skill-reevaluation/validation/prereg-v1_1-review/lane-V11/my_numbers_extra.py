"""Two supporting checks for findings.txt (lane tmp/reeval-v1_1-review).

1. Kiefer and Vogelsang's b = 1 one-sided 95% critical value: batch-means Monte Carlo error of the simulated quantile
   (20 batches of 10,000 paths, 2,000 steps), so the comparison with the quoted 3.764 states its own error.
2. Delta(S^2) a year for monthly R2 of 0.25% and 0.5% at an annual Sharpe ratio of 0.374 (Campbell and Thompson's
   identity), against the source check's 0.030 to 0.061.
"""

import json
import math
from pathlib import Path

import numpy as np

LANE = Path(__file__).resolve().parent


def batch_q95(nbatch, per, nstep, seed):
    rng = np.random.default_rng(seed)
    qs = []
    r = np.arange(1, nstep + 1) / nstep
    for _ in range(nbatch):
        e = rng.standard_normal((per, nstep))
        w = np.cumsum(e, axis=1) / math.sqrt(nstep)
        bb = w - r[None, :] * w[:, -1:]
        t = w[:, -1] / np.sqrt(2.0 * np.mean(bb * bb, axis=1))
        qs.append(float(np.quantile(t, 0.95)))
    qs = np.array(qs)
    return float(qs.mean()), float(qs.std(ddof=1) / math.sqrt(nbatch))


def main():
    q, se = batch_q95(20, 10_000, 2000, 271828)
    s_m2 = 0.374**2 / 12.0
    ds2 = {f"{r2:.4f}": 12.0 * r2 * (1 + s_m2) / (1 - r2) for r2 in (0.0025, 0.005)}
    out = {"kv_b1_q95_batch_mean": q, "kv_b1_q95_batch_se": se, "quoted": 3.764, "z": (q - 3.764) / se, "deltaS2_year_from_monthly_R2": ds2}
    print(json.dumps(out, indent=1))
    (LANE / "my_numbers_extra.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
