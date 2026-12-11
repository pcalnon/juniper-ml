"""O2 check, second leg: the exact realized squared Sharpe ratio formula (my_numbers.realized_sr2) against simulation
at finite R2, so the closed-form limit (1 - 3 S^2) / (1 + S^2) rests on a formula checked by Monte Carlo."""

import importlib.util
import json
import math
from pathlib import Path

import numpy as np

LANE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mynum", LANE / "my_numbers.py")
mynum = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mynum)


def main():
    rows = []
    rng = np.random.default_rng(424242)
    for h in (1, 21, 63):
        s2 = 0.40**2 * h / 252.0
        for r2 in (0.02, 0.05):
            sims = []
            for _ in range(8):
                n = 5_000_000
                mu = math.sqrt(s2) + math.sqrt(r2) * rng.standard_normal(n)
                r = mu + math.sqrt(1 - r2) * rng.standard_normal(n)
                x = mu * r
                sims.append((x.mean() / x.std()) ** 2)
            exact = mynum.realized_sr2(s2, r2)
            rows.append({"h": h, "R2": r2, "exact": exact, "mc_mean": float(np.mean(sims)), "mc_se": float(np.std(sims, ddof=1) / math.sqrt(len(sims)))})
    for row in rows:
        row["z"] = (row["mc_mean"] - row["exact"]) / row["mc_se"]
        print(f"h {row['h']:2d} R2 {row['R2']}: exact {row['exact']:.6f}  MC {row['mc_mean']:.6f} +- {row['mc_se']:.6f}  z {row['z']:+.2f}")
    (LANE / "my_numbers_o2_mc.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
