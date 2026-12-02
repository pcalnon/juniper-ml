"""Part C (S1) per-dataset / per-universe checks."""
import json
from collections import defaultdict

from vlib import load, resolve, summ, mean

recs = load("results/s1_ofat.jsonl.gz")
cells, _ = resolve(recs, "grids/g01_ofat_service_knobs.json")

# fold sizes per dataset
seen = {}
for r in recs:
    ds = r["dataset"]
    if ds in seen:
        continue
    seen[ds] = ([f["n_train"] for f in r["result"]["folds"]], [f["n_eval"] for f in r["result"]["folds"]], r["result"]["pooled"]["n"], r["result"]["pooled"].get("n_dates"))
for ds in sorted(seen):
    print(ds, "n_train", seen[ds][0], "n_eval", seen[ds][1], "pooled n", seen[ds][2], "n_dates", seen[ds][3])

# RFF width per universe
print("\n-- rff-features-r1 per universe")
by = defaultdict(lambda: defaultdict(list))
for c in cells:
    if c["block"] == "rff-features-r1":
        by[c["dataset"].split("_")[0]][c["axis"]["rff_features"]].append(c["rec"]["result"]["cv_r2"])
for u in sorted(by):
    row = {k: round(mean(v), 4) for k, v in sorted(by[u].items())}
    best = min(row, key=lambda k: row[k])
    print(u, row, "worst(peak) at", best)

# hit == hitB per dataset for heavily-regularised rows
print("\n-- hit vs hitB per dataset")
for blk, key, val in [("rff-ridge", "ridge", 10000.0), ("rff-ridge", "ridge", 30000.0), ("rff-ridge", "ridge", 100000.0), ("linear-ridge", "ridge", 1000000.0)]:
    cs = [c for c in cells if c["block"] == blk and c["axis"].get(key) == val]
    eq = sum(1 for c in cs if c["rec"]["result"]["pooled"]["hit_rate"] == c["rec"]["result"]["pooled"]["hit_rate_trainmean"])
    pm = [c["rec"]["result"]["pooled"].get("pred_mean") for c in cs]
    print(blk, val, "hit==hitB exactly in", eq, "of", len(cs))

# cells with r2os > 0
print("\n-- cells with pooled r2os > 0 (S1)")
for c in cells:
    p = c["rec"]["result"]["pooled"]
    if p["r2_os_vs_trainmean"] > 0:
        print(c["block"], c["axis"], c["dataset"], f"r2os={p['r2_os_vs_trainmean']:+.6f} dm={p['dm_t_vs_trainmean']:+.3f} cv={c['rec']['result']['cv_r2']:+.5f}")

# baseline AAPL 2015-2022 lb64
for c in cells:
    if c["block"] == "rff-ridge" and c["axis"]["ridge"] == 1.0 and c["dataset"] == "aapl_2015-2022_lb64":
        print("\nbaseline aapl_2015-2022_lb64 cv_r2", c["rec"]["result"]["cv_r2"])

# theta diagnostics at lb64 (data-driven default theta)
th = defaultdict(set)
for r in recs:
    if r["cfg"].get("theta") is None:
        for f in r["result"]["folds"]:
            th[r["dataset"]].add(f["diagnostics"].get("theta"))
print("\n-- data-driven theta per dataset", {k: sorted(v) for k, v in sorted(th.items())})
