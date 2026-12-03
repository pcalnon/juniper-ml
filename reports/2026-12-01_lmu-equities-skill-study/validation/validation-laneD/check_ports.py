"""Lane D validation: per-run ports / teardown / dataset metas in the archived cells, plus registry path sanity.

argv: CELLS_ROOT EVIDENCE_DIR
"""
import glob
import json
import os
import sys
from collections import defaultdict

cells_root, ev = sys.argv[1], sys.argv[2]


def load(p):
    with open(p) as fh:
        return json.load(fh)


for suite in sorted(os.listdir(cells_root)):
    runs = sorted(glob.glob(os.path.join(cells_root, suite, "cells", "*", "*")))
    multi = []
    by_port = defaultdict(list)
    print(f"== {suite}: {len(runs)} runs")
    for run in runs:
        cell = os.path.basename(os.path.dirname(run))
        rid = os.path.basename(run)
        metas = glob.glob(os.path.join(run, "data", "*.meta.json"))
        if len(metas) > 1:
            multi.append((cell, [os.path.basename(m)[:40] for m in metas]))
        pj = os.path.join(run, "ports.json")
        if os.path.exists(pj):
            ports = load(pj)
            for k, v in ports.items():
                by_port[(k, json.dumps(v))].append(cell)
    shared = {k: v for k, v in by_port.items() if len(v) > 1}
    print("   runs with >1 dataset meta:", len(multi))
    for m in multi:
        print("     ", m)
    print("   shared ports:", {f"{k[0]}={k[1]}": v for k, v in shared.items()} if shared else "none")
    if "013550Z" in suite:
        for run in runs:
            cell = os.path.basename(os.path.dirname(run))
            p = load(os.path.join(run, "ports.json"))
            t = load(os.path.join(run, "teardown.json")) if os.path.exists(os.path.join(run, "teardown.json")) else None
            print(f"     {cell} {os.path.basename(run)} ports={json.dumps(p, sort_keys=True)}")
            print(f"        teardown={json.dumps(t, sort_keys=True)[:400]}")

for rname in ("datasets.json", "datasets_confirmation.json"):
    reg = load(os.path.join(ev, rname))
    bad = [n for n, e in reg.items() if os.path.basename(e["path"]) != e["dataset_id"] + ".npz"]
    print(f"{rname}: entries whose NPZ filename != dataset_id.npz: {bad}")
