"""Lane B: power of the A.6 criterion for a SHRUNK oracle p = m + eps * s (eps = 0.01): the most DM-sensitive use of
a known signal (dm_t is scale-free as eps -> 0). Brackets the minimum detectable R2 with the full oracle of s04."""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], "none"]
spec = importlib.util.spec_from_file_location("s04", os.path.join(HERE, "s04_capacity_and_power.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)  # defines eval_rows / H; part 'none' runs nothing
np = S.np
H = S.H
rng = np.random.default_rng(7)
for ds in ("aapl_2015-2022_lb64", "aapl_2017-2024_lb32", "megacap5_2015-2022_lb64", "sector5_2017-2024_lb32", "c1_2015-2022_lb64", "c2_2015-2022_lb32", "sector5_2019-2026_lb64"):
    _y, _t, _tdt, _f, rows = S.eval_rows(ds, "y")
    yv, m = rows["y"], rows["train_mean"]
    sig = yv.std()
    out = []
    for rho in (0.0, 0.0005, 0.001, 0.002, 0.005):
        hits = 0
        for _ in range(200):
            s = rng.normal(0.0, sig * np.sqrt(rho / (1.0 - rho)), size=len(yv)) if rho > 0 else np.zeros(len(yv))
            g = s if rho > 0 else rng.normal(0.0, sig, size=len(yv))  # under rho = 0 the 'oracle' direction is pure noise
            pm = H.pooled_metrics({"y": yv + s, "pred": m + 0.01 * g, "train_mean": m, "date": rows["date"], "ticker": rows["ticker"], "fold": rows["fold"]})
            hits += int(pm["r2_os_vs_trainmean"] > 0 and (pm["dm_t_vs_trainmean"] or -9) > 2)
        out.append(f"R2={rho:g}: P={hits / 200:.2f}")
    print(f"{ds:26s} shrunk oracle (eps 0.01): " + "  ".join(out), flush=True)
