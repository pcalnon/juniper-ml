"""Prototype switches at their 'identity' values vs the plain service model (fast-check never compares these)."""
import json
import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import load_harness, registry  # noqa: E402

H = load_harness()
import numpy as np  # noqa: E402

reg = registry()
DS = sys.argv[1] if len(sys.argv) > 1 else "aapl_2015-2022_lb32"
arrays = H.load_arrays(reg[DS]["path"])

PAIRS = [
    ({"readout": "rff", "ridge": 1.0, "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None}, {"gamma_scale": 1.0}),
    ({"readout": "rff", "ridge": 100.0, "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None}, {"gamma_scale": 1.0}),
    ({"readout": "linear", "ridge": "gcv", "d": 16, "theta": None}, {"theta_multipliers": [1.0]}),
    ({"readout": "rff", "ridge": 1000.0, "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None}, {"theta_multipliers": [1.0]}),
    ({"readout": "linear", "ridge": 1000.0, "d": 16, "theta": None}, {"alignment": "previous", "features": "raw"}),
    ({"readout": "linear", "ridge": "gcv", "d": 16, "theta": None}, {"feature_subset": None}),
    ({"readout": "linear", "ridge": "gcv", "d": 16, "theta": None}, {"feature_subset": list(range(15))}),
    ({"readout": "rff", "ridge": "gcv", "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None}, {"gamma_scale": 1.0}),
]
for base, proto in PAIRS:
    a = H.run_crossval(arrays, base, keep_predictions=True)
    b = H.run_crossval(arrays, {**base, "proto": proto}, keep_predictions=True)
    same = a["_rows"]["pred"] == b["_rows"]["pred"]
    same_diag = [f["diagnostics"] for f in a["folds"]] == [f["diagnostics"] for f in b["folds"]]
    mx = max(abs(x - y) for x, y in zip(a["_rows"]["pred"], b["_rows"]["pred"]))
    print(f"{'SAME' if same and same_diag else 'DIFF'} pred={same} diag={same_diag} max|dp|={mx:.2e} cv_r2 {a['cv_r2']:+.6g} vs {b['cv_r2']:+.6g} model={type(H.make_model({**base, 'proto': proto})).__name__} base={json.dumps(base)} proto={json.dumps(proto)}")
