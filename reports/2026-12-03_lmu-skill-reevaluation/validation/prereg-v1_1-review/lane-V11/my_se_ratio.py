"""Independent path for the P1 standard-error ratios v1.1 quotes (line L2 measured them on run A's raw records).

For no-skill positions independent of the returns (sign +-1, mean zero), block scores are uncorrelated, so the mean
score's variance is the sum of per-block variances over the squared count. Amended statistic (each block demeaned by
the mean of the fold's later blocks, the last block not scored): block k of K has variance s^2 (1 + 1/(K - k)), k = 1..K-1.
v1.0's statistic (each block demeaned by the fold's own block mean, every block scored): s^2 (1 - 1/K), k = 1..K.
Blocks per fold from the L2 note's D4.2 (look-back 64): four folds of floor(253 / h) blocks and a last fold holding
the rest of B (B = 1265, 630, 420, 250, 124, 59, 29, 19 at h 1 to 63).
"""

import json
import math
from pathlib import Path

LANE = Path(__file__).resolve().parent
B = {1: 1265, 2: 630, 3: 420, 5: 250, 10: 124, 21: 59, 42: 29, 63: 19}
QUOTED = {1: (1.02, 1.06), 2: (1.02, 1.06), 3: (1.02, 1.06), 5: (1.02, 1.06), 10: (1.11, 1.11), 21: (1.22, 1.22), 42: (1.42, 1.46), 63: (1.65, 1.73)}


def ratio(folds):
    va = sum(sum(1 + 1 / (k_tot - k) for k in range(1, k_tot)) for k_tot in folds)
    na = sum(k_tot - 1 for k_tot in folds)
    vo = sum(k_tot * (1 - 1 / k_tot) for k_tot in folds)
    no = sum(folds)
    return math.sqrt(va / vo) * no / na, na, no


def main():
    out = {}
    for h, b in B.items():
        k1 = 253 // h
        folds = [k1] * 4 + [b - 4 * k1]
        r, na, no = ratio(folds)
        lo, hi = QUOTED[h]
        out[h] = {"folds": folds, "B_amended": na, "B_v10": no, "se_ratio_theory": r, "quoted": [lo, hi]}
        print(f"h {h:2d} folds {folds} B {no}->{na}: theory {r:.4f}; quoted {lo}-{hi}")
    (LANE / "my_se_ratio.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
