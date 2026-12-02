#!/usr/bin/env python3
"""
Probe: when the linear readout's GCV reports ``null_model=True`` ("the fit abstains at the ceiling"), what does the
returned fit actually predict on the eval fold, and which memory columns carry the excursion?

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-01
Status: ad-hoc -- investigation (LMU equities skill study)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md

For one dataset, one linear/gcv configuration and each fold, it fits the readout the service fits (the harness's
fast path, proven identical to the model's own fit), then reports:

* the GCV selection (lambda, at_edge, null_model) and the eval r2 of the returned fit;
* the eval r2 the intercept-only model (the train-fold mean) would have scored -- what an abstention returns;
* the largest |z| of an eval row in the TRAIN-standardised memory block, and the (feature, Legendre order) column it
  sits in; the train-fold std of that column;
* max |prediction - train mean| on the eval rows.

Usage (recurrence env interpreter):
    $PY util/ad-hoc/2026-12-01_lmu_equities_gcv_abstention_probe.py --registry R.json --dataset NAME --d 16 --theta 10 --out OUT.json
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("lmu_harness", os.path.join(HERE, "2026-12-01_lmu_equities_harness.py"))
H = importlib.util.module_from_spec(_spec)
sys.modules["lmu_harness"] = H  # a dataclass in the module needs its module registered before it executes
sys.argv = [sys.argv[0], "--blas-threads", "1", *sys.argv[1:]] if "--blas-threads" not in sys.argv else sys.argv
_spec.loader.exec_module(H)

import numpy as np  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--blas-threads", default="1")
    ap.add_argument("--registry", required=True)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--d", type=int, default=16)
    ap.add_argument("--theta", type=float, default=None)
    ap.add_argument("--ridge", default="gcv")
    ap.add_argument("--out", required=True)
    ap.add_argument("--feature-ratios", default=None, help="also record, for this feature's memory columns in each fold's TRAINING block: train std, max |M|, std / max |M|, std / max |input|, and max |M| on the eval rows")
    args = ap.parse_args()
    ridge = args.ridge if args.ridge == "gcv" else float(args.ridge)
    registry = H._read_json(args.registry)
    arrays = H.load_arrays(registry[args.dataset]["path"])
    cfg = {"readout": "linear", "ridge": ridge, "d": args.d, "theta": args.theta}
    proto = dict(H.PROTO_DEFAULTS)
    seq, X, y = H.prepare_pool(arrays, proto)
    folds, _ = H.build_folds(seq, n_folds=5, scheme="expanding", embargo=None, min_train=None, embargo_days=None)
    aux = {k: np.asarray(v) for k, v in seq.fit_kwargs().items()}
    y2 = y if y.ndim > 1 else y[:, None]
    cache = H._BlockCache(X, aux["dt"])
    rows = []
    for i, fold in enumerate(folds):
        tr, ev = np.asarray(fold.train_idx), np.asarray(fold.eval_idx)
        model, _train_metrics, pred = H._fast_fit_predict(cfg, proto, cache, aux, y2, tr, ev)
        readout = model._readout
        block = cache.block(model.d, model.theta, "previous", None)
        mean, std = H.model_readouts._standardize_fit(block[tr])
        z_eval = (block[ev] - mean) / std
        col = int(np.argmax(np.max(np.abs(z_eval), axis=0)))
        null_pred = np.full(y2[ev].shape, float(np.mean(y2[tr])))
        rows.append(
            {
                "fold": i,
                "n_train": int(len(tr)),
                "theta": float(model.theta),
                "ridge_selected": float(readout.ridge),
                "gcv_at_edge": readout.gcv_at_edge_,
                "null_model": readout.null_model_,
                "eval_r2_returned_fit": H.regression_metrics(y2[ev], pred.reshape(y2[ev].shape))["r2"],
                "eval_r2_intercept_only": H.regression_metrics(y2[ev], null_pred)["r2"],
                "max_abs_eval_z": float(np.max(np.abs(z_eval))),
                "max_z_column": {"feature": H.FEATURE_NAMES[col // model.d], "legendre_order": col % model.d},
                "train_std_of_that_column": float(std[col]),
                "train_std_raw_of_that_column": float(np.std(block[tr][:, col])),
                "max_abs_pred_minus_train_mean": float(np.max(np.abs(pred.reshape(-1) - float(np.mean(y2[tr]))))),
            }
        )
        if args.feature_ratios:
            f = H.FEATURE_NAMES.index(args.feature_ratios)
            cols = block[tr][:, f * model.d : (f + 1) * model.d]
            ev_cols = block[ev][:, f * model.d : (f + 1) * model.d]
            input_scale = float(np.max(np.abs(X[tr][:, :, f])))
            rows[-1]["feature_ratios"] = {
                "feature": args.feature_ratios,
                "train_input_min": float(np.min(X[tr][:, :, f])),
                "train_input_max": float(np.max(X[tr][:, :, f])),
                "per_order": [
                    {
                        "order": k,
                        "train_std": float(cols[:, k].std()),
                        "train_max_abs": float(np.max(np.abs(cols[:, k]))),
                        "std_over_own_max": float(cols[:, k].std() / max(np.max(np.abs(cols[:, k])), 1e-300)),
                        "std_over_input_scale": float(cols[:, k].std() / input_scale) if input_scale > 0 else None,
                        "eval_max_abs": float(np.max(np.abs(ev_cols[:, k]))),
                    }
                    for k in range(model.d)
                ],
            }
        r = rows[-1]
        print(f"fold {i}: n_train={r['n_train']} lambda={r['ridge_selected']:.3g} edge={r['gcv_at_edge']} null={r['null_model']} r2(returned)={r['eval_r2_returned_fit']:.4g} r2(intercept)={r['eval_r2_intercept_only']:.4g} max|z|={r['max_abs_eval_z']:.3g} at {r['max_z_column']} train std={r['train_std_of_that_column']:.3g} max|pred-mean|={r['max_abs_pred_minus_train_mean']:.3g}")
    with open(args.out, "w") as fh:
        json.dump({"dataset": args.dataset, "checksum": registry[args.dataset]["checksum"], "cfg": cfg, "folds": rows}, fh, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
