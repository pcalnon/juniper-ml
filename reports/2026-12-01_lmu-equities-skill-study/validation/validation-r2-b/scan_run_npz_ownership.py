#!/usr/bin/env python3
"""Round-2 lane b: scan every run dir of the study's live suites (read-only) and classify how the harness's
``_run_dataset_npz`` would pick the run's NPZ:

* OWN1     -- exactly one NPZ and it is the manifest's dataset;
* FOREIGN1 -- exactly one NPZ and it is NOT the manifest's dataset (the harness takes it anyway);
* MULTI    -- several NPZs; the manifest decides;
* NONE     -- no NPZ.

Also reports what ``_run_cell_id`` would return for each run (imports the harness by path; no side effects
other than the BLAS env pin it does at import).
"""
from __future__ import annotations

import glob
import importlib.util
import json
import os
import sys

ROOT = os.path.expanduser("~/.local/state/juniper-experiments/suites")
SUITES = [
    "lmu-equities-l1-lookback-datasets-20261202T003343Z",
    "lmu-equities-c0-confirmation-mint-20261202T004245Z",
    "lmu-equities-c1-confirmation-2015-2022-20261202T013550Z",
    "lmu-equities-c3-confirmation-2019-2026-20261202T013704Z",
    "lmu-equities-c1-confirmation-2015-2022-20261202T014235Z",
]


def load_harness(path: str):
    sys.argv = [path]  # the harness pins BLAS from sys.argv at import
    spec = importlib.util.spec_from_file_location("lmu_harness", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["lmu_harness"] = mod  # dataclasses with string annotations look the module up
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    harness = load_harness(sys.argv[1])
    counts: dict[str, int] = {}
    for sid in SUITES:
        suite = os.path.join(ROOT, sid)
        runs = harness._harcot_runs(suite)
        all_rows = [json.loads(line) for line in open(os.path.join(suite, "registry.jsonl"))]
        print(f"== {sid}: {len(all_rows)} registry rows, {len(runs)} runs selected by _harcot_runs")
        for run in runs:
            npz = sorted(harness._run_npz(run))
            man = json.load(open(os.path.join(run, "manifest.json")))
            own = (man.get("dataset") or {}).get("dataset_id")
            stems = [os.path.basename(p)[: -len(".npz")] for p in npz]
            if not npz:
                kind = "NONE"
            elif len(npz) == 1:
                kind = "OWN1" if stems[0] == own else "FOREIGN1"
            else:
                kind = "MULTI"
            pick = harness._run_dataset_npz(run)
            pick_stem = os.path.basename(pick)[: -len(".npz")] if pick else None
            cv = os.path.exists(os.path.join(run, "artifacts", "results", "crossval_response.json"))
            counts[kind] = counts.get(kind, 0) + 1
            cell = harness._run_cell_id(run)
            if kind != "OWN1" or sid.startswith("lmu-equities-c1-confirmation-2015-2022-20261202T013550Z"):
                print(f"  {kind:8s} run={os.path.basename(run)} cell_id(harness)={cell} own={own and own[-16:]} picked={pick_stem and pick_stem[-16:]} crossval={cv}")
        cells = {harness._run_cell_id(r) for r in runs}
        print(f"  distinct cell ids the harness assigns: {sorted(cells)}")
    print("counts:", json.dumps(counts, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
