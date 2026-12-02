"""What does the S2 figure's top-row point actually average? (plots.py takes varied[0] only.)"""
import json
import os
import statistics
import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import REPORTS, load_script  # noqa: E402

A = load_script("2026-12-01_lmu_equities_analyze.py", "lmu_analyze")
recs = A.resolve_by_grid(A.load([os.path.join(REPORTS, "results", "g02_prototypes.jsonl.gz")]), os.path.join(REPORTS, "grids", "g02_prototypes.json"), os.path.join(REPORTS, "datasets.json"))
for block in ("feat-linear-1000", "feat-rff-1"):
    brecs = [r for r in recs if r["tags"]["block"] == block]
    flat = [A.flatten(r["cfg"]) for r in brecs]
    keys = sorted({k for f in flat for k in f})
    varied = [k for k in keys if len({json.dumps(f.get(k), sort_keys=True) for f in flat}) > 1]
    print(block, "varied keys:", varied, "-> plots.py x-axis:", varied[0])
    for uni in ("aapl", "megacap5", "sector5"):
        for align in ("previous", "current"):
            sel = [r for r, f in zip(brecs, flat) if f.get("proto.alignment") == align and r["dataset"].startswith(uni + "_")]
            per_feat = {}
            for r, f in zip(brecs, flat):
                if f.get("proto.alignment") == align and r["dataset"].startswith(uni + "_"):
                    per_feat.setdefault(f["proto.features"], []).append(r["result"]["cv_r2"])
            plotted = statistics.fmean(r["result"]["cv_r2"] for r in sel)
            print(f"   {uni:9s} {align:8s} plotted point = mean of {len(sel)} records over {len(per_feat)} feature modes = {plotted:+.4f}; per mode: " + ", ".join(f"{k} {statistics.fmean(v):+.4f}" for k, v in per_feat.items()))
