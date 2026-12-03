"""Recompute the B.4 constant-predictor reference independently (own fold scoring), and compare to null_reference_dev.json."""
import json
import os
import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import REPORTS, load_harness, registry  # noqa: E402

H = load_harness()
import numpy as np  # noqa: E402

reg = registry()
with open(os.path.join(REPORTS, "results", "null_reference_dev.json")) as fh:
    stored = json.load(fh)
print("stored datasets:", len({r["dataset"] for r in stored}), sorted({r["dataset"] for r in stored})[:3], "...")
D12 = sorted(k for k in reg if k.endswith("_lb32") or k.endswith("_lb64"))
by = {(r["dataset"], r["target"]): r for r in stored}
for target in ("y", "abs"):
    tm, zero = [], []
    for ds in D12:
        arrays = H.load_arrays(reg[ds]["path"])
        seq = H.sequence_data_from_arrays(arrays, "trainval")
        y = np.asarray(seq.y, dtype=np.float64)[:, 0]
        if target == "abs":
            y = np.abs(y)
        folds, _ = H.build_folds(seq, n_folds=5, scheme="expanding", embargo=None, min_train=None, embargo_days=None)
        r_tm, r_z = [], []
        for f in folds:
            tr, ev = np.asarray(f.train_idx), np.asarray(f.eval_idx)
            ye = y[ev]
            sst = np.sum((ye - ye.mean()) ** 2)
            r_tm.append(1 - np.sum((ye - y[tr].mean()) ** 2) / sst)
            r_z.append(1 - np.sum(ye ** 2) / sst)
        tm.append(np.mean(r_tm))
        zero.append(np.mean(r_z))
        s = by.get((ds, target))
        if s is not None and (abs(s["train_mean"]["cv_r2"] - tm[-1]) > 1e-12 or abs(s["zero"]["cv_r2"] - zero[-1]) > 1e-12):
            print("  MISMATCH", ds, target, s["train_mean"]["cv_r2"], tm[-1], s["zero"]["cv_r2"], zero[-1])
    stored_tm = [by[(ds, target)]["train_mean"]["cv_r2"] for ds in D12]
    stored_z = [by[(ds, target)]["zero"]["cv_r2"] for ds in D12]
    print(f"target={target}: indep train_mean {np.mean(tm):+.5f} zero {np.mean(zero):+.5f} | stored-mean-over-12 train_mean {np.mean(stored_tm):+.5f} zero {np.mean(stored_z):+.5f}")
