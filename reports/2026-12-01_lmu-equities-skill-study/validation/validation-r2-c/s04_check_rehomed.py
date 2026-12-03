#!/usr/bin/env python3
"""Round-2 lane c: the rehomed registries and suite registries differ from the committed ones only in paths.
Usage: python3 -I s04_check_rehomed.py WORKTREE_ROOT"""

import json
import os
import sys

W = sys.argv[1]
R = os.path.join(W, "reports", "2026-12-01_lmu-equities-skill-study")
V = os.path.join(W, "tmp", "validation-r2-c")
for name, out in (("datasets.json", "datasets.rehomed.json"), ("datasets_confirmation.json", "datasets_confirmation.rehomed.json")):
    a = json.load(open(os.path.join(R, name)))
    b = json.load(open(os.path.join(V, out)))
    keys_diff = set()
    for k in a:
        for f in set(a[k]) | set(b[k]):
            if a[k].get(f) != b[k].get(f):
                keys_diff.add(f)
    paths_ok = all(os.path.isfile(b[k]["path"]) and b[k]["path"].startswith(os.path.join(V, "lmu-archive")) for k in b)
    print(f"{name}: names equal {set(a) == set(b)}; fields that differ: {sorted(keys_diff)}; every rehomed path is a file under lmu-archive: {paths_ok}")
    hosts = sorted({os.path.dirname(a[k]['path']).split('/cells/')[0] if '/cells/' in a[k]['path'] else os.path.dirname(os.path.dirname(a[k]['path'])) for k in a})
    print(f"  committed path roots: {hosts}")
    print(f"  committed paths that exist on this host: {sum(os.path.isfile(a[k]['path']) for k in a)}/{len(a)}")
for suite in sorted(os.listdir(os.path.join(V, "lmu-cells"))):
    a = [json.loads(x) for x in open(os.path.join(R, "service", "suites", suite, "registry.jsonl"))]
    b = [json.loads(x) for x in open(os.path.join(V, "lmu-cells", suite, "registry.jsonl"))]
    diff = set()
    for x, y in zip(a, b):
        for f in set(x) | set(y):
            if x.get(f) != y.get(f):
                diff.add(f)
    outcomes = {}
    for x in a:
        outcomes[x.get("outcome")] = outcomes.get(x.get("outcome"), 0) + 1
    live = sum(1 for x in a if x.get("run_dir") and os.path.isdir(x["run_dir"]))
    print(f"{suite}: rows {len(a)}/{len(b)}; cells {len({x['cell_id'] for x in a})}; outcomes {outcomes}; fields that differ {sorted(diff)}; rows without run_dir {sum(1 for x in a if not x.get('run_dir'))}; committed run dirs alive on this host {live}")
    print(f"  row keys: {sorted(a[0])}")
