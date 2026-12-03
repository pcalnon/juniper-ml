"""Fast vs slow vs sweep path for the guard/clamp prototypes on a FIVE-ticker pool (fast_check ran them single-ticker only)."""
import json
import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import load_harness, registry  # noqa: E402

H = load_harness()
reg = registry()
DS = sys.argv[1] if len(sys.argv) > 1 else "megacap5_2015-2022_lb32"
path = reg[DS]["path"]
arrays = H.load_arrays(path)
CFGS = [
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"const_guard": 1e-8, "null_abstain": True}},
    {"readout": "linear", "ridge": "gcv", "d": 2, "theta": None, "proto": {"clamp": True}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": 10.0, "proto": {"std_guard": 1e-8}},
    {"readout": "rff", "ridge": "gcv", "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None, "proto": {"const_guard": 1e-8, "null_abstain": True}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"clamp": True, "const_guard": 1e-8, "null_abstain": True, "theta_multipliers": [0.1, 0.33, 1.0]}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"target": "abs", "features": "ret_range", "alignment": "current"}},
]
for cfg in CFGS:
    slow = H.run_crossval(arrays, cfg, keep_predictions=True)
    fast = H.run_crossval(arrays, cfg, keep_predictions=True, fast=True)
    w = H._worker({"task_id": "x", "dataset": DS, "checksum": reg[DS]["checksum"], "path": path, "cfg": cfg, "tags": {}})
    ok = slow["_rows"]["pred"] == fast["_rows"]["pred"] and [f["diagnostics"] for f in slow["folds"]] == [f["diagnostics"] for f in fast["folds"]] and [f["train_metrics"] for f in slow["folds"]] == [f["train_metrics"] for f in fast["folds"]] and w["ok"] and w["result"]["fold_r2"] == slow["fold_r2"] and w["result"]["pooled"] == slow["pooled"]
    mx = max(abs(a - b) for a, b in zip(slow["_rows"]["pred"], fast["_rows"]["pred"]))
    print(f"{'IDENTICAL' if ok else 'DIFFERENT'} max|dp|={mx:.2e} cv_r2={slow['cv_r2']:+.6g} {DS} {json.dumps(cfg, sort_keys=True)}", flush=True)
