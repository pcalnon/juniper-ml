"""(1) g06's emitted cfg (theta key dropped) vs the ranked S1 cfg (theta: null), bit-exact on D.
(2) Panel volatility target: what does a per-TICKER train mean score against the pooled train mean?"""
import json
import os
import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import REPORTS, load_harness, registry, results  # noqa: E402

H = load_harness()
import numpy as np  # noqa: E402

reg = registry()
with open(os.path.join(REPORTS, "grids", "g06_confirmation.json")) as fh:
    g06 = json.load(fh)
emitted = g06["blocks"][0]["base"]
s1 = {(r["dataset"], json.dumps(r["cfg"], sort_keys=True)): r["result"] for r in results("s1_ofat.jsonl.gz") if r.get("ok")}
ranked = {"readout": "rff", "d": 16, "theta": None, "rff_features": 256, "rff_gamma": "median", "ridge": 100000.0}
for ds in ("aapl_2017-2024_lb64", "sector5_2015-2022_lb32"):
    res = H.run_crossval(H.load_arrays(reg[ds]["path"]), emitted, fast=True)
    stored = s1[(ds, json.dumps(ranked, sort_keys=True))]
    print("emitted", json.dumps(emitted, sort_keys=True), ds, "fold_r2 identical to ranked S1 record:", res["fold_r2"] == stored["fold_r2"], "pooled identical:", res["pooled"] == stored["pooled"])

# (2) per-ticker train-mean on |y|, same folds, pooled R2 vs the pooled train mean
for ds in ("megacap5_2015-2022_lb32", "megacap5_2017-2024_lb64", "sector5_2015-2022_lb32", "aapl_2015-2022_lb32"):
    a = H.load_arrays(reg[ds]["path"])
    seq = H.sequence_data_from_arrays(a, "trainval")
    y = np.abs(np.asarray(seq.y, float)[:, 0])
    tk = seq.ticker_code
    folds, _ = H.build_folds(seq, n_folds=5, scheme="expanding", embargo=None, min_train=None, embargo_days=None)
    sse_p = sse_m = 0.0
    for f in folds:
        tr, ev = np.asarray(f.train_idx), np.asarray(f.eval_idx)
        m = y[tr].mean()
        per = {t: y[tr][tk[tr] == t].mean() for t in np.unique(tk[tr])}
        p = np.array([per.get(t, m) for t in tk[ev]])
        sse_p += np.sum((y[ev] - p) ** 2)
        sse_m += np.sum((y[ev] - m) ** 2)
    print(f"{ds}: per-ticker train-mean of |y| -> pooled R2 vs train mean {1 - sse_p / sse_m:+.4f}")
