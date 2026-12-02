"""Fast path (cached blocks, incl. the sweep's _cached_pool / _worker path) vs slow path on configs g00* never ran."""
import json
import sys
import time

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import load_harness, registry  # noqa: E402

H = load_harness()
import numpy as np  # noqa: E402

reg = registry()
DS = sys.argv[1] if len(sys.argv) > 1 else "aapl_2015-2022_lb32"
path = reg[DS]["path"]
arrays = H.load_arrays(path)

CFGS = [
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"features": "window_z"}},
    {"readout": "linear", "ridge": 1000.0, "d": 16, "theta": None, "proto": {"features": "returns_min", "alignment": "current"}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"target": "abs", "features": "ret_range", "alignment": "current"}},
    {"readout": "linear", "ridge": "gcv", "d": 1, "theta": 10.0, "proto": {"target": "abs", "features": "absret", "alignment": "current"}},
    {"readout": "linear", "ridge": "gcv", "d": 8, "theta": 21.0, "proto": {"target": "abs", "features": "absret_range", "alignment": "current"}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"feature_subset": [3]}},
    {"readout": "rff", "ridge": 1000.0, "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None, "proto": {"feature_subset": [0, 1, 2, 3, 4, 5, 6, 12, 13]}},
    {"readout": "linear", "ridge": "gcv", "d": 8, "theta": None, "proto": {"target": "abs", "features": "absret_range", "alignment": "current", "theta_multipliers": [0.05, 0.2, 1.0, 3.0]}},
    {"readout": "rff", "ridge": "gcv", "rff_features": 256, "rff_gamma": "median", "d": 8, "theta": None, "proto": {"target": "abs", "features": "absret_range", "alignment": "current"}},
    {"readout": "linear", "ridge": 0.0, "d": 8, "theta": None, "proto": {"target": "abs", "features": "absret_range", "alignment": "current"}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"clamp": True, "const_guard": 1e-8, "null_abstain": True, "theta_multipliers": [0.1, 0.33, 1.0]}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"target": "abs", "features": "absret_range", "alignment": "current", "clamp": True}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"const_guard": 1e-8, "null_abstain": True, "features": "logrel"}},
    {"readout": "rff", "ridge": 100.0, "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None, "proto": {"gamma_scale": 0.0625}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": 365.0, "proto": {"const_guard": 1e-8, "null_abstain": True}},
    {"readout": "linear", "ridge": 10.0, "d": 16, "theta": None, "proto": {"const_guard": 1e-8}},
    {"readout": "rff", "ridge": "gcv", "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None, "proto": {"const_guard": 1e-8, "null_abstain": True}},
    {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"features": "returns", "alignment": "current", "const_guard": 1e-8, "null_abstain": True, "clamp": True}},
]

worst = 0
for cfg in CFGS:
    t0 = time.perf_counter()
    slow = H.run_crossval(arrays, cfg, keep_predictions=True)
    fast = H.run_crossval(arrays, cfg, keep_predictions=True, fast=True)
    # the sweep's own path: per-process pool cache shared across tasks
    task = {"task_id": "x", "dataset": DS, "checksum": reg[DS]["checksum"], "path": path, "cfg": cfg, "tags": {}}
    w = H._worker(task)
    ok_w = w["ok"]
    sweep_res = w.get("result")
    same_pred = slow["_rows"]["pred"] == fast["_rows"]["pred"]
    same_r2 = slow["fold_r2"] == fast["fold_r2"]
    same_diag = [f["diagnostics"] for f in slow["folds"]] == [f["diagnostics"] for f in fast["folds"]]
    same_train = [f["train_metrics"] for f in slow["folds"]] == [f["train_metrics"] for f in fast["folds"]]
    same_sweep = ok_w and sweep_res["fold_r2"] == slow["fold_r2"] and sweep_res["pooled"] == slow["pooled"] and [f["diagnostics"] for f in sweep_res["folds"]] == [f["diagnostics"] for f in slow["folds"]]
    mx = max(abs(a - b) for a, b in zip(slow["_rows"]["pred"], fast["_rows"]["pred"]))
    worst = max(worst, mx)
    status = "IDENTICAL" if (same_pred and same_r2 and same_diag and same_train and same_sweep) else "DIFFERENT"
    print(f"{status} pred={same_pred} r2={same_r2} diag={same_diag} train={same_train} sweep={same_sweep} max|dp|={mx:.2e} cv_r2={slow['cv_r2']:+.5g} {time.perf_counter() - t0:.1f}s {json.dumps(cfg, sort_keys=True)}", flush=True)
    if not ok_w:
        print("   worker error:", w["error"])
print("worst", worst)
