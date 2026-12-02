"""Lane D validation: the archived L1 crossval responses (cells.tar.gz) vs the stored values parity_l1_blas2.jsonl
recorded from the live run dirs, and vs the live run dirs themselves (read-only), byte for byte.

argv: EVIDENCE_DIR CELLS_ROOT
"""
import filecmp
import glob
import json
import os
import sys

ev, cells_root = sys.argv[1], sys.argv[2]
sid = "lmu-equities-l1-lookback-datasets-20261202T003343Z"
arch = {os.path.basename(p): p for p in glob.glob(os.path.join(cells_root, sid, "cells", "*", "*"))}
with open(os.path.join(ev, "parity_l1_blas2.jsonl")) as fh:
    par = [json.loads(line) for line in fh]
eq = neq = 0
for r in par:
    rid = os.path.basename(r["run"].rstrip("/"))
    with open(os.path.join(arch[rid], "artifacts", "results", "crossval_response.json")) as fh:
        cv = json.load(fh)
    if [f["eval_metrics"]["r2"] for f in cv["folds"]] == r["stored_fold_r2"]:
        eq += 1
    else:
        neq += 1
print(f"parity_l1_blas2 stored fold r2 == archived crossval_response: {eq} equal, {neq} different")
same = diff = gone = 0
for rid, p in arch.items():
    for rel in ("manifest.json", "ports.json", "teardown.json", "config/experiment.yaml", "artifacts/results/crossval_response.json"):
        live = os.path.join(os.path.expanduser("~/.local/state/juniper-experiments"), rid, rel)
        a = os.path.join(p, rel)
        if not os.path.exists(a):
            continue
        if not os.path.exists(live):
            gone += 1
        elif filecmp.cmp(a, live, shallow=False):
            same += 1
        else:
            diff += 1
print(f"archived L1 run files vs live run root: identical {same}, different {diff}, live copy gone {gone}")
