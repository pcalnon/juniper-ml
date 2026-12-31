#!/usr/bin/env python
"""Lane L5R2S: a second seed and design for the calibration of a block t at long horizons (R1-S5's rule).
Created: 2026-12-30. Status: single-use. No L5 data is read."""
import numpy as np
from scipy import stats

rng = np.random.default_rng(77)


def resample(x, mb, R):
    """Stationary bootstrap by geometric blocks, a second implementation (block by block)."""
    n = len(x)
    out = np.empty((R, n))
    for r in range(R):
        filled = 0
        while filled < n:
            s, ln = rng.integers(n), rng.geometric(1 / mb)
            ln = min(ln, n - filled)
            out[r, filled:filled + ln] = x[(s + np.arange(ln)) % n]
            filled += ln
    return out


for n, h in ((14, 63), (19, 63), (59, 21)):
    res = {2: [], 4: []}
    for _ in range(150):
        x = rng.standard_normal(n)
        x -= x.mean()
        for mb in (2, 4):
            y = resample(x, mb, 1000)
            t = y.mean(1) * np.sqrt(n) / y.std(1, ddof=1)
            res[mb].append(np.mean(t > stats.t.ppf(.95, n - 1)))
    a, b = np.array(res[2]), np.array(res[4])
    ok = lambda v: np.abs(v - .05) <= .0207
    print(f"normal iid blocks, B {n} (h {h}): the t is exact (size 0.05); calibrated rate {a.mean():.3f} at b, {b.mean():.3f} at 2b;"
          f" passes both {np.mean(ok(a) & ok(b)):.2f}; fails low at 2b {np.mean(b < .05 - .0207):.2f}, fails high at either {np.mean((a > .0707) | (b > .0707)):.2f}")
