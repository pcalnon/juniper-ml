"""Recompute g07 held-out records with the current harness; also check the holdout partitions are disjoint in time."""
import json
import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import load_harness, registry, results  # noqa: E402

H = load_harness()
import numpy as np  # noqa: E402

reg = registry()
recs = results("g07_holdout_dev.jsonl.gz")
print(len(recs), "g07 records")
diffs = 0
for r in recs:
    if not r["dataset"].endswith("_lb32"):
        continue
    arrays = H.load_arrays(reg[r["dataset"]]["path"])
    now = H.run_holdout(arrays, r["cfg"])
    same = now["test_metrics"] == r["result"]["test_metrics"] and now["pooled"] == r["result"]["pooled"] and now["diagnostics"] == r["result"]["diagnostics"]
    diffs += 0 if same else 1
    if not same:
        print("DIFF", r["dataset"], json.dumps(r["cfg"], sort_keys=True))
print("lb32 holdout records recomputed; differ:", diffs)
# partition time order (train ends before test begins, per ticker)
for ds in ("aapl_2015-2022_lb32", "megacap5_2017-2024_lb64"):
    a = H.load_arrays(reg[ds]["path"])
    tr, te = H.sequence_data_from_arrays(a, "train"), H.sequence_data_from_arrays(a, "test")
    for t in np.unique(tr.ticker_code):
        print(ds, "ticker", t, "train last", tr.window_end_date[tr.ticker_code == t].max(), "test first", te.window_end_date[te.ticker_code == t].min())
