#!/usr/bin/env python3
"""Round-2 lane b fixture: a one-cell run_suite suite dir, a fake harcot store, a registry and a harness results file
to exercise ``2026-12-01_lmu_equities_service_tables.py``'s protocol pairing (round-1 lane C #5) and its fold-count
handling.

Layout written under the directory given as argv[1]:
  suite/registry.jsonl, runs/run-svc/...             one service cell, protocol = the base's (n_folds 5, expanding)
  harcot/cells/c000-h/run-h/...                      one stored cell: same dataset, model and protocol, but 4 folds
  registry.json                                      dataset name -> dataset id
  harness_default_last.jsonl                         record A (default protocol, = service) then record B
  harness_nondefault_first.jsonl                     record B then record A
  harness_nondefault_only.jsonl                      record B only
Record B is measured with ``"embargo": 0`` and ``"n_folds": 5`` as TOP-LEVEL cfg keys -- where the harness keeps its
protocol keys (``run_crossval`` reads ``cfg[k] for k in PROTOCOL_DEFAULTS``) -- and has different fold r2.
"""
from __future__ import annotations

import json
import os
import sys

import yaml

DS_ID = "equities_seq-6.0.0-fixture000000001"
PARAMS = {"symbols": ["KO", "HD", "UNH", "NEE", "ORCL"], "start_date": "2015-01-01", "end_date": "2022-01-01", "lookback": 32}
MODEL = {"d": 16, "theta": None, "readout": "rff", "ridge": 1.0, "rff_features": 256, "rff_gamma": "median"}
SERVICE_R2 = [-0.1, -0.2, -0.3, -0.4, -0.5]
OTHER_R2 = [-0.11, -0.21, -0.31, -0.41, -0.51]


def write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(text)


def make_run(run: str, fold_r2: list[float]) -> None:
    exp = {"dataset": {"generator": "equities_seq", "params": PARAMS}, "train": MODEL, "crossval": {"enabled": True, "n_folds": 5, "scheme": "expanding", "min_train": None}}
    write(os.path.join(run, "config", "experiment.yaml"), yaml.safe_dump(exp))
    cv = {"eval_aggregate": {"r2": sum(fold_r2) / len(fold_r2)}, "eval_std": {"r2": 0.0}, "folds": [{"eval_metrics": {"r2": r}} for r in fold_r2], "folding": {"n_folds": len(fold_r2)}}
    write(os.path.join(run, "artifacts", "results", "crossval_response.json"), json.dumps(cv))
    write(os.path.join(run, "manifest.json"), json.dumps({"dataset": {"dataset_id": DS_ID, "meta": {"checksum": "abc"}}, "environment": {"thread_env": None}}))


def main() -> int:
    root = os.path.abspath(sys.argv[1])
    svc_run = os.path.join(root, "runs", "run-svc")
    make_run(svc_run, SERVICE_R2)
    write(os.path.join(root, "suite", "registry.jsonl"), json.dumps({"cell_id": "c000-svc", "run_dir": svc_run, "outcome": "succeeded"}) + "\n")
    make_run(os.path.join(root, "harcot", "cells", "c000-h", "run-h"), SERVICE_R2[:4])  # 4 folds: a fold-count mismatch
    write(os.path.join(root, "registry.json"), json.dumps({"c1_2015-2022_lb32": {"dataset_id": DS_ID, "checksum": "abc"}}))
    rec_a = {"ok": True, "dataset": "c1_2015-2022_lb32", "cfg": dict(MODEL), "result": {"fold_r2": SERVICE_R2}}
    rec_b = {"ok": True, "dataset": "c1_2015-2022_lb32", "cfg": {**MODEL, "n_folds": 5, "embargo": 0}, "result": {"fold_r2": OTHER_R2}}
    write(os.path.join(root, "harness_default_last.jsonl"), json.dumps(rec_b) + "\n" + json.dumps(rec_a) + "\n")
    write(os.path.join(root, "harness_nondefault_last.jsonl"), json.dumps(rec_a) + "\n" + json.dumps(rec_b) + "\n")
    write(os.path.join(root, "harness_nondefault_only.jsonl"), json.dumps(rec_b) + "\n")
    print(f"fixture written under {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
