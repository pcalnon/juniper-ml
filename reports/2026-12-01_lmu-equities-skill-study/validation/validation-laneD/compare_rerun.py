"""Lane D validation: re-run records (committed harness) vs the committed result records, by task_id.

argv: EXPECTED_JSONL RERUN_JSONL
"""
import json
import sys
from collections import Counter

with open(sys.argv[1]) as fh:
    exp = {json.loads(line)["task_id"]: json.loads(line) for line in fh}
with open(sys.argv[2]) as fh:
    got = {}
    for line in fh:
        r = json.loads(line)
        got[r["task_id"]] = r
summary = Counter()
for tid, e in exp.items():
    g = got.get(tid)
    hv = e["fingerprint"]["harness_sha256"][:12]
    if g is None:
        summary[(hv, "MISSING")] += 1
        continue
    er, gr = e["result"], g["result"]
    fold = er["fold_r2"] == gr["fold_r2"]
    pooled = er["pooled"] == gr["pooled"]
    diag = [f.get("diagnostics") for f in er["folds"]] == [f.get("diagnostics") for f in gr["folds"]]
    full = er == gr
    status = "IDENTICAL" if full else ("fold+pooled+diag equal" if fold and pooled and diag else "DIFFERENT")
    summary[(hv, status)] += 1
    if status != "IDENTICAL":
        keys = sorted(set(er) | set(gr))
        dk = [k for k in keys if er.get(k) != gr.get(k)]
        print(status, hv, e["tags"].get("block"), e["dataset"], "differing result keys:", dk)
        if not fold:
            mx = max(abs(a - b) for a, b in zip(er["fold_r2"], gr["fold_r2"])) if len(er["fold_r2"]) == len(gr["fold_r2"]) else "len"
            print("   max |fold r2 diff|", mx)
for k, v in sorted(summary.items()):
    print(v, k)
