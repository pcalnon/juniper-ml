"""C.1: per-dataset hit vs hitB for the heavily regularised rows; pred_mean sign; per-dataset worst cv for 'sane' rows."""
from vlib import load, resolve

recs = load("results/s1_ofat.jsonl.gz")
cells, _ = resolve(recs, "grids/g01_ofat_service_knobs.json")
for blk, val in (("rff-ridge", 10000.0), ("linear-ridge", 1000000.0)):
    for c in cells:
        if c["block"] == blk and c["axis"]["ridge"] == val:
            p = c["rec"]["result"]["pooled"]
            if p["hit_rate"] != p["hit_rate_trainmean"]:
                print(blk, val, c["dataset"], f"hit={p['hit_rate']:.5f} hitB={p['hit_rate_trainmean']:.5f} diff={p['hit_rate'] - p['hit_rate_trainmean']:+.5f} n={p['n']} -> rows differing ~{abs(p['hit_rate'] - p['hit_rate_trainmean']) * p['n']:.0f}")

print("\nper-dataset worst cv_r2 of 'sane' S1 rows (RFF ridge>=30, linear ridge>=1e4):")
for blk, vals in (("rff-ridge", (30.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0, 30000.0, 100000.0)), ("linear-ridge", (10000.0, 30000.0, 100000.0, 1000000.0))):
    for v in vals:
        cs = [c for c in cells if c["block"] == blk and c["axis"]["ridge"] == v]
        w = min(cs, key=lambda c: c["rec"]["result"]["cv_r2"])
        print(f"  {blk} {v}: worst {w['rec']['result']['cv_r2']:+.4f} ({w['dataset']})")

v3 = load("results/g03_volatility_control_trends.jsonl.gz")
c3, _ = resolve(v3, "grids/g03_volatility_control_trends.json")
cs = [c for c in c3 if c["block"] == "vol-readout-linear" and c["axis"]["ridge"] == 0.0]
w = min(cs, key=lambda c: c["rec"]["result"]["cv_r2"])
print(f"\nvol ridge 0 worst per-dataset cv_r2 {w['rec']['result']['cv_r2']:+.4f} ({w['dataset']}); all: {[round(c['rec']['result']['cv_r2'], 4) for c in cs]}")
