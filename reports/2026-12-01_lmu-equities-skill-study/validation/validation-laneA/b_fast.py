"""fast_check.jsonl: identity flags, speed-ups, prototype coverage."""
import json
import os
import statistics

from vlib import R

with open(os.path.join(R, "fast_check.jsonl")) as fh:
    fc = [json.loads(line) for line in fh if line.strip()]
print("records", len(fc))
first24 = fc[:24]
print("first 24 datasets:", sorted({r["dataset"] for r in first24}))
allflags = [all(r[k] for k in ("identical", "predictions", "fold_r2", "train_metrics", "diagnostics")) and r["max_abs_pred_diff"] == 0.0 for r in fc]
print("all-identical (all flags, 0 pred diff):", sum(allflags), "of", len(fc))
print("first-24 all identical:", sum(allflags[:24]))
sp = [r["slow_s"] / r["fast_s"] for r in first24]
print("first-24 median speed-up: %.2f  (min %.1f max %.1f)" % (statistics.median(sp), min(sp), max(sp)))
spa = [r["slow_s"] / r["fast_s"] for r in fc]
print("all-39 median speed-up: %.2f" % statistics.median(spa))
cov = set()
for r in fc:
    p = r["cfg"].get("proto") or {}
    for k, v in p.items():
        cov.add(f"{k}={json.dumps(v)}")
print("prototype switches covered:", sorted(cov))
for r in fc:
    print("  ", r["dataset"], json.dumps(r["cfg"], sort_keys=True), "ident", r["identical"])
