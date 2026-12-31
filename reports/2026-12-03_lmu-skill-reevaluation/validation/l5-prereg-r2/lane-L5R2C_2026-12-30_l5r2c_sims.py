#!/usr/bin/env python
"""Lane L5R2C: independent synthetic checks of lane L5R2S's three numeric limits. No L5 data. Created: 2026-12-30. Single-use."""
import sys

import numpy as np
from scipy import stats

rng = np.random.default_rng(77)


def stat_boot_idx(n, mean_block, R):
    """Politis-Romano indices, built by run starts rather than step by step."""
    restart = rng.random((R, n)) < 1 / mean_block
    restart[:, 0] = True
    pos = np.arange(n)
    last = np.maximum.accumulate(np.where(restart, pos, 0), axis=1)
    start = rng.integers(0, n, (R, n))
    return (np.take_along_axis(start, last, 1) + pos - last) % n


def calib(B, m, reps=600):
    hits = lows = 0
    q = stats.t.ppf(0.95, B - 1)
    for _ in range(reps):
        x = rng.standard_normal(B)
        x -= x.mean()
        rate = []
        for mb in (m, 2 * m):
            y = x[stat_boot_idx(B, mb, 1000)]
            t = y.mean(1) / (y.std(1, ddof=1) / np.sqrt(B) + 1e-300)
            rate.append(np.mean(t > q))
        inside = [abs(r - 0.05) <= 0.0207 for r in rate]
        hits += all(inside)
        lows += rate[1] < 0.05 - 0.0207
    return hits / reps, lows / reps


def union(k_sets, k_d, rho_set, rho_d, margin, holm, reps=100000):
    """k_sets datasets x k_d configurations, equicorrelated; null everywhere; share of draws in which a unit supports."""
    z = (np.sqrt(rho_set) * rng.standard_normal((reps, 1, 1)) + np.sqrt(rho_d) * rng.standard_normal((reps, k_sets, 1))
         + np.sqrt(1 - rho_set - rho_d) * rng.standard_normal((reps, k_sets, k_d)))
    m = k_sets * k_d
    crit = stats.norm.ppf(1 - 0.05 / (2 * m if holm == 2 else m if holm else 1))
    return np.mean((np.abs(z) > max(crit, margin)).any((1, 2)))


def boot_mean(x, mb, B):
    n = len(x)
    out = np.empty(B)
    for i in range(0, B, 1000):
        out[i:i + 1000] = x[stat_boot_idx(n, mb, 1000)].mean(1)
    return out


for name, B in (("h 63, 14 blocks", 14), ("h 63, 19 blocks", 19), ("h 42", 29), ("h 21", 59)):
    a, lo = calib(B, 2)
    print(f"calibration, exact t, {name}: both rates in the band {a:.2f}; rate at 2b below the band {lo:.2f}")
for lab, rs, rd in (("weak", 0.05, 0.45), ("middle", 0.35, 0.35), ("strong", 0.6, 0.25)):
    print(f"union, 22 x 3 null contrasts, {lab} dependence:", "; ".join(f"margin {m} SE: unadjusted {union(22, 3, rs, rd, m, 0):.2f}, Holm over units {union(22, 3, rs, rd, m, 1):.3f}, Holm over units and directions {union(22, 3, rs, rd, m, 2):.3f}" for m in (1.0, 2.5)))
if "tail" in sys.argv:
    for h, R in ((21, 400), (63, 400)):
        c = np.zeros(2)
        for _ in range(R):
            e = rng.standard_t(5, 1265 + h - 1)
            s = np.concatenate([[0], np.cumsum(e)])
            x = s[h:] - s[:-h]
            p = max(np.mean(boot_mean(x, mb, 4000) >= 0) for mb in (2 * h, 4 * h))
            c += [p <= 0.05, p <= 0.05 / 16]
        print(f"tail h {h}: rejection at 0.05 {c[0] / R:.3f}, at 0.05/16 {c[1] / R:.4f} ({c[1] / R * 320:.1f} times nominal), R {R}")
