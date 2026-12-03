#!/usr/bin/env python3
"""Round-2 lane b: the duplicated task ids of a committed results file -- how many, which harness versions wrote each
copy, whether the copies are equal (result except wall-clock), and what compare_results.py's dict load keeps."""
import gzip
import json
import sys

path = sys.argv[1]
recs = [json.loads(line) for line in gzip.open(path, "rt") if line.strip()]
by: dict[str, list] = {}
for i, r in enumerate(recs):
    by.setdefault(r["task_id"], []).append((i, r))
dups = {t: v for t, v in by.items() if len(v) > 1}
print(f"{path}: {len(recs)} records, {len(by)} task ids, {len(dups)} duplicated")
for t, v in sorted(dups.items()):
    res = [{k: x for k, x in r["result"].items() if k != "seconds"} for _, r in v]
    print(f"  {t}: lines {[i + 1 for i, _ in v]} shas {[r['fingerprint']['harness_sha256'][:8] for _, r in v]} pids {[r.get('pid') for _, r in v]} equal={all(x == res[0] for x in res)}")
