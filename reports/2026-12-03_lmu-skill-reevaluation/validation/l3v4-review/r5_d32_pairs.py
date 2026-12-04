"""Lane R: at d 32, numpy's eigenvalues paired with the exact ones (from V4's JSON, whose exact values r3 certified to
2.9e-30), by minimum total distance and by nearest exact value, to describe the error the #248 comment narrates: which
modes numpy moves out (more negative) and which in. Pure JSON + scipy's assignment. Writes r5_d32_pairs.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
V4 = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l3" / "v4_dead_mode_map.json"
DEAD_RE_LAMBDA_AT_RATIO_1 = -53 * np.log(2.0)


def main() -> int:
    rec = json.loads(V4.read_text(encoding="utf-8"))["eigenvalues"]["32"]
    nump = np.array([complex(a, b) for a, b in rec["numpy_eigenvalues"]])
    exact = np.array([complex(float(a), float(b)) for a, b in rec["exact_eigenvalues_50_digits"]])
    cost = np.abs(nump[:, None] - exact[None, :])
    r, c = linear_sum_assignment(cost)
    pairs = sorted(((exact[j], nump[i]) for i, j in zip(r, c)), key=lambda p: (p[0].real, p[0].imag))
    rows = [{"exact": [round(e.real, 4), round(e.imag, 4)], "numpy": [round(x.real, 4), round(x.imag, 4)], "d_re": round(x.real - e.real, 4), "exact_dead_at_ratio_1": bool(e.real < DEAD_RE_LAMBDA_AT_RATIO_1), "numpy_dead_at_ratio_1": bool(x.real < DEAD_RE_LAMBDA_AT_RATIO_1)} for e, x in pairs if e.imag >= 0]
    moved_out = sum(1 for p in rows if p["d_re"] < -0.5)
    moved_in = sum(1 for p in rows if p["d_re"] > 0.5)
    out = {"threshold_re_lambda_ratio_1": DEAD_RE_LAMBDA_AT_RATIO_1, "pairs_upper_half_plane": rows, "conjugate_pairs_moved_out_by_more_than_0.5": moved_out, "conjugate_pairs_moved_in_by_more_than_0.5": moved_in, "exact_dead": int(np.sum(exact.real < DEAD_RE_LAMBDA_AT_RATIO_1)), "numpy_dead": int(np.sum(nump.real < DEAD_RE_LAMBDA_AT_RATIO_1))}
    (HERE / "r5_d32_pairs.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for p in rows:
        print(p)
    print({k: v for k, v in out.items() if k != "pairs_upper_half_plane"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
