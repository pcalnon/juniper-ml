"""C.3 and E.1: the GCV-abstention probe JSONs, read directly (round-2 lane a)."""

import json
import os

from vlib import p

for name in sorted(os.listdir(p("probes"))):
    d = json.load(open(p("probes", name)))
    print(f"== {name}: top keys {list(d.keys())}")
    for k, v in d.items():
        if k != "folds":
            print(f"   {k}: {json.dumps(v)[:200]}")
    for f in d["folds"]:
        keys = [k for k in f.keys() if k != "feature_ratios"]
        line = "   fold " + " ".join(f"{k}={f[k]!r}" if not isinstance(f[k], float) else f"{k}={f[k]:.4g}" for k in keys if not isinstance(f[k], (dict, list)))
        mz = f.get("max_z_column") or {}
        line += f" maxz_col={mz.get('feature')}/{mz.get('legendre_order')}"
        print(line[:600])
        fr = f.get("feature_ratios")
        if fr:
            po_ = fr["per_order"]
            own = [x["std_over_own_max"] for x in po_ if x["order"] >= 1]
            sc = [x["std_over_input_scale"] for x in po_]
            print(f"      ratios {fr['feature']}: input {fr.get('train_input_min')}..{fr.get('train_input_max')}; order0 std/own-max {po_[0]['std_over_own_max']:.3g}; orders>=1 std/own-max {min(own):.3g}..{max(own):.3g}; all orders std/input-scale {min(sc):.3g}..{max(sc):.3g}; n orders {len(po_)}")
