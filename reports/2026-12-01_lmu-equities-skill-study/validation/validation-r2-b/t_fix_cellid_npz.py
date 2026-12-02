#!/usr/bin/env python3
"""Round-2 lane b: validate the proposed harness fixes for _run_cell_id (fixes.json H-CELLID) and _run_dataset_npz
(H-NPZ) on every run of the five live suites and the harcot store, without editing the harness: the fixed functions
are defined here (same text as fixes.json) and compared with the committed ones and with each suite registry's
cell ids. Also the single-foreign-NPZ fixture of t_parity.py (P5). Read-only on the sources."""
from __future__ import annotations

import glob
import importlib.util
import json
import os
import sys

W = os.getcwd()
SUITES = os.path.expanduser("~/.local/state/juniper-experiments/suites")
HARCOT = "/home/pcalnon/Development/python/Juniper/juniper-harcot/reports/studies/first-readout-sweep-20261118T010315Z"


def load_harness():
    sys.argv = ["x"]
    spec = importlib.util.spec_from_file_location("lmu_harness", os.path.join(W, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["lmu_harness"] = mod
    spec.loader.exec_module(mod)
    return mod


H = load_harness()


def fixed_run_cell_id(run: str) -> str:
    manifest = os.path.join(run, "manifest.json")
    if os.path.exists(manifest):
        doc = H._read_json(manifest)
        if doc.get("cell_id"):
            return str(doc["cell_id"])
        config_path = doc.get("config_path") or ""
        if os.path.basename(os.path.dirname(os.path.dirname(config_path))) == "cells":
            return os.path.basename(os.path.dirname(config_path))
    return os.path.basename(os.path.dirname(run))


def fixed_run_dataset_npz(run: str):
    npz = sorted(H._run_npz(run))
    manifest = os.path.join(run, "manifest.json")
    if os.path.exists(manifest):
        ds_id = (H._read_json(manifest).get("dataset") or {}).get("dataset_id")
        if ds_id:
            hits = [p for p in npz if os.path.basename(p) == f"{ds_id}.npz"]
            return hits[0] if len(hits) == 1 else None
    return npz[0] if len(npz) == 1 else None


def main() -> int:
    ok_cell = ok_npz = n = 0
    changed_npz = []
    for sid in sorted(os.listdir(SUITES)):
        if not sid.startswith("lmu-equities-"):
            continue
        suite = os.path.join(SUITES, sid)
        reg = {json.loads(line)["run_dir"]: json.loads(line)["cell_id"] for line in open(os.path.join(suite, "registry.jsonl")) if json.loads(line).get("run_dir")}
        for run in H._harcot_runs(suite):
            n += 1
            ok_cell += fixed_run_cell_id(run) == reg[run]
            a, b = H._run_dataset_npz(run), fixed_run_dataset_npz(run)
            ok_npz += a == b
            if a != b:
                changed_npz.append((run, a, b))
    hn = hc = 0
    for run in H._harcot_runs(HARCOT):
        hn += 1
        hc += fixed_run_cell_id(run) == H._run_cell_id(run) and fixed_run_dataset_npz(run) == H._run_dataset_npz(run)
    print(f"live suites: {n} runs; fixed cell id == registry cell id for {ok_cell}; fixed NPZ pick == committed pick for {ok_npz} (differences: {changed_npz})")
    print(f"harcot store: {hn} runs; fixed cell id and NPZ pick unchanged for {hc}")
    p5 = glob.glob(os.path.join(W, "tmp", "validation-r2-b", "fx_parity", "P5", "cells", "*", "*"))
    for run in p5:
        print(f"P5 single foreign NPZ: committed pick {os.path.basename(H._run_dataset_npz(run) or 'None')}; fixed pick {fixed_run_dataset_npz(run)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
