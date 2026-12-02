#!/usr/bin/env python3
"""
Service-side tables of the LMU x equities study: read a run_suite suite dir (the experiment interface's own records),
tabulate cv_r2 per cell, and compare every cell whose dataset and model repeat a stored harcot cell (a duplicate
service measurement) fold by fold.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-01
Status: ad-hoc -- investigation (LMU equities skill study)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md

Standard library + PyYAML. Usage:
    python3 util/ad-hoc/2026-12-01_lmu_equities_service_tables.py --suite SUITE_DIR [--harcot-study STUDY_DIR] [--out OUT.json]
"""

from __future__ import annotations

import argparse
import glob
import json
import os

import yaml

UNIVERSES = {
    frozenset({"AAPL"}): "aapl",
    frozenset({"AAPL", "MSFT", "GOOGL", "AMZN", "NVDA"}): "megacap5",
    frozenset({"JPM", "XOM", "JNJ", "PG", "CAT"}): "sector5",
    frozenset({"KO", "HD", "UNH", "NEE", "ORCL"}): "c1",
    frozenset({"WMT", "CSCO", "MRK", "HON", "PEP"}): "c2",
}
MODEL_KEYS = ("readout", "ridge", "d", "theta", "rff_features", "rff_gamma")
#: Two cells pair only if their cross-validation protocol matches too (round-1 lane C #5: MODEL_KEYS alone would pair
#: cells that differ only in protocol). A key absent from a cell's `crossval` block reads as None; the harness side
#: fills its own defaults (the harness's PROTOCOL_DEFAULTS), so a service cell that leaves n_folds or scheme to the
#: service default does not pair -- conservative.
PROTOCOL_KEYS = ("n_folds", "scheme", "min_train", "embargo", "embargo_days")
HARNESS_PROTOCOL_DEFAULTS = {"n_folds": 5, "scheme": "expanding", "min_train": None, "embargo": None, "embargo_days": None}


def _fold_diff(a: list, b: list):
    """max |a - b| over the folds, or None when the fold counts differ (zip would silently truncate)."""
    if len(a) != len(b):
        return None
    return max((abs(x - y) for x, y in zip(a, b, strict=True)), default=None)


def _json(path: str):
    with open(path) as fh:
        return json.load(fh)


def _yaml(path: str):
    with open(path) as fh:
        return yaml.safe_load(fh)


def cell_record(run: str) -> dict | None:
    resp = os.path.join(run, "artifacts", "results", "crossval_response.json")
    if not os.path.exists(resp):
        return None
    exp = _yaml(os.path.join(run, "config", "experiment.yaml"))
    params = exp["dataset"]["params"]
    cv = _json(resp)
    manifest = _json(os.path.join(run, "manifest.json"))
    return {
        "run": run,
        "dataset_id": manifest["dataset"]["dataset_id"],
        "checksum": (manifest["dataset"].get("meta") or {}).get("checksum") if isinstance(manifest["dataset"].get("meta"), dict) else manifest["dataset"].get("checksum"),
        "universe": UNIVERSES.get(frozenset(params["symbols"]), "-".join(sorted(params["symbols"]))),
        "window": f"{params['start_date'][:4]}-{params['end_date'][:4]}",
        "lookback": params["lookback"],
        "model": {k: (exp.get("train") or {}).get(k) for k in MODEL_KEYS},
        "protocol": {k: (exp.get("crossval") or {}).get(k) for k in PROTOCOL_KEYS},
        "cv_r2": cv["eval_aggregate"]["r2"],
        "cv_r2_std": cv["eval_std"]["r2"],
        "fold_r2": [f["eval_metrics"]["r2"] for f in cv["folds"]],
        "n_folds": cv["folding"]["n_folds"],
        "thread_env": (manifest.get("environment") or {}).get("thread_env"),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True)
    ap.add_argument("--harcot-study", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--compare-harness", default=None, help="a harness results JSONL measuring the same cells (service-supported rows only)")
    ap.add_argument("--registry", default=None, help="the harness registry that maps dataset names to ids (with --compare-harness)")
    args = ap.parse_args()
    rows = []
    with open(os.path.join(args.suite, "registry.jsonl")) as fh:
        latest = {}
        for line in fh:
            row = json.loads(line)
            latest[row["cell_id"]] = row
    for cell_id in sorted(latest):
        row = latest[cell_id]
        rec = cell_record(row["run_dir"]) if row.get("run_dir") else None
        if rec:
            rec["cell_id"] = cell_id
            rows.append(rec)
    stored = {}
    if args.harcot_study:
        for run in glob.glob(os.path.join(args.harcot_study, "cells", "*", "*")):
            rec = cell_record(run)
            if rec:
                stored[(rec["dataset_id"], json.dumps(rec["model"], sort_keys=True), json.dumps(rec["protocol"], sort_keys=True))] = rec
    dups = []
    for rec in rows:
        other = stored.get((rec["dataset_id"], json.dumps(rec["model"], sort_keys=True), json.dumps(rec["protocol"], sort_keys=True)))
        if other:
            dups.append({"cell_id": rec["cell_id"], "dataset_id": rec["dataset_id"], "exact": rec["fold_r2"] == other["fold_r2"], "max_abs_fold_r2_diff": _fold_diff(rec["fold_r2"], other["fold_r2"]), "fold_counts_equal": len(rec["fold_r2"]) == len(other["fold_r2"]), "this_threads": rec["thread_env"], "stored_threads": other["thread_env"], "stored_run": other["run"]})
    windows = sorted({r["window"] for r in rows})
    lookbacks = sorted({r["lookback"] for r in rows})
    # One row per (universe, window, model): with several models per dataset (C1, C3) the table printed only the last
    # cell of each, unlabelled (round-2 lane b). A one-model suite (L1) prints exactly as before.
    models = sorted({json.dumps(r["model"], sort_keys=True) for r in rows})
    many = len(models) > 1
    print("| universe | window | " + ("model | " if many else "") + " | ".join(f"lb{lb}" for lb in lookbacks) + " |")
    print("|---|---|" + ("---|" if many else "") + "---|" * len(lookbacks))
    for uni in sorted({r["universe"] for r in rows}):
        for win in windows:
            for model in models:
                cells = {r["lookback"]: r for r in rows if r["universe"] == uni and r["window"] == win and json.dumps(r["model"], sort_keys=True) == model}
                if cells:
                    m = json.loads(model)
                    print(f"| {uni} | {win} | " + (f"{m['readout']}/{m['ridge']} | " if many else "") + " | ".join(f"{cells[lb]['cv_r2']:+.4f} ({cells[lb]['n_folds']}f)" if lb in cells else "--" for lb in lookbacks) + " |")
    print(f"\n{len(dups)} duplicate service measurement(s): {sum(d['exact'] for d in dups)} exact, max |fold r2 diff| {max((d['max_abs_fold_r2_diff'] or 0) for d in dups) if dups else 0:.2e}")
    unequal_dups = sum(not d["fold_counts_equal"] for d in dups)
    if unequal_dups:  # their max |diff| is None, which the max above reads as 0
        print(f"WARNING: {unequal_dups} duplicate(s) with unequal fold counts were not compared")
    harness_cmp = []
    if args.compare_harness:
        # Service cell vs harness record of the same dataset (by dataset_id through the registry) and model.
        with open(args.registry) as fh:
            registry = json.load(fh)
        by_id = {v["dataset_id"]: k for k, v in registry.items()}
        harness = {}
        import gzip

        opener = gzip.open if args.compare_harness.endswith(".gz") else open
        with opener(args.compare_harness, "rt") as fh:
            for line in fh:
                rec = json.loads(line)
                if rec.get("ok") and not (rec["cfg"].get("proto") or {}):
                    model = {k: rec["cfg"].get(k) for k in MODEL_KEYS}
                    # The harness keeps its protocol keys at the TOP level of cfg (run_crossval, cfg_from_run); it never
                    # writes cfg["protocol"], so reading that key paired every harness record as default-protocol.
                    protocol = {**HARNESS_PROTOCOL_DEFAULTS, **{k: rec["cfg"][k] for k in PROTOCOL_KEYS if k in rec["cfg"]}}
                    harness[(rec["dataset"], json.dumps(model, sort_keys=True), json.dumps({k: protocol.get(k) for k in PROTOCOL_KEYS}, sort_keys=True))] = rec["result"]["fold_r2"]
        for rec in rows:
            name = by_id.get(rec["dataset_id"])
            model = {k: rec["model"].get(k) for k in MODEL_KEYS}
            other = harness.get((name, json.dumps(model, sort_keys=True), json.dumps(rec["protocol"], sort_keys=True)))
            if other is not None:
                harness_cmp.append({"cell_id": rec["cell_id"], "dataset": name, "model": model, "protocol": rec["protocol"], "exact": rec["fold_r2"] == other, "max_abs_fold_r2_diff": _fold_diff(rec["fold_r2"], other), "fold_counts_equal": len(rec["fold_r2"]) == len(other), "service_cv_r2": rec["cv_r2"]})
        unequal = sum(not c["fold_counts_equal"] for c in harness_cmp)
        print(f"{len(harness_cmp)} cell(s) matched to harness records: {sum(c['exact'] for c in harness_cmp)} exact, {unequal} with unequal fold counts, max |fold r2 diff| {max((c['max_abs_fold_r2_diff'] or 0.0 for c in harness_cmp), default=0):.2e}")
    if args.out:
        with open(args.out, "w") as fh:
            json.dump({"suite": args.suite, "cells": rows, "duplicates": dups, "harness_comparison": harness_cmp}, fh, indent=2, sort_keys=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
