#!/usr/bin/env python3
"""Round-2 lane c: a stricter task-by-task comparison than util/ad-hoc/2026-12-02_lmu_equities_compare_results.py.

Pairs records by (task_id or a cfg/dataset key, block tag, occurrence) so records that SHARE a task_id are each compared
(the README's script keys a dict by task_id, so a second record with the same id silently replaces the first).
Compares every top-level field except the run-specific ones (fingerprint, finished_at, pid, wall) and, inside
`result`, everything except `seconds`. Reports record counts, duplicate task ids, and fingerprint fields.
Usage: python3 -I s13_strict_compare.py FRESH.jsonl COMMITTED.jsonl[.gz]"""

import collections
import gzip
import json
import sys

RUN_SPECIFIC = {"fingerprint", "finished_at", "pid", "wall"}


def load(p):
    opener = gzip.open if p.endswith(".gz") else open
    with opener(p, "rt") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def key(r):
    tid = r.get("task_id") or json.dumps([r["dataset"], r["cfg"]], sort_keys=True)
    return (tid, (r.get("tags") or {}).get("block", ""))


def norm(r):
    out = {k: v for k, v in r.items() if k not in RUN_SPECIFIC}
    if isinstance(out.get("result"), dict):
        out["result"] = {k: v for k, v in out["result"].items() if k != "seconds"}
    return out


new, old = load(sys.argv[1]), load(sys.argv[2])
for label, recs in (("fresh", new), ("committed", old)):
    ids = collections.Counter(r.get("task_id") for r in recs)
    dup = {k: v for k, v in ids.items() if v > 1}
    fps = collections.Counter(json.dumps(sorted((r.get("fingerprint") or {}).keys())) for r in recs)
    shas = collections.Counter(((r.get("fingerprint") or {}).get("harness_sha256") or "none")[:12] for r in recs)
    print(f"{label}: records {len(recs)}, distinct task_id {len(ids)}, task ids held by >1 record: {len(dup)} ({sum(dup.values())} records); harness {dict(shas)}; fingerprint key sets {len(fps)}")
groups_new, groups_old = collections.defaultdict(list), collections.defaultdict(list)
for r in new:
    groups_new[key(r)].append(r)
for r in old:
    groups_old[key(r)].append(r)
missing = sorted(set(groups_old) - set(groups_new))
extra = sorted(set(groups_new) - set(groups_old))
differ = []
compared = 0
for k in sorted(set(groups_old) & set(groups_new)):
    a, b = groups_new[k], groups_old[k]
    if len(a) != len(b):
        differ.append((k, f"occurrences {len(a)} vs {len(b)}"))
        continue
    for x, y in zip(a, b):
        compared += 1
        nx, ny = norm(x), norm(y)
        if nx != ny:
            keys = sorted(f for f in set(nx) | set(ny) if nx.get(f) != ny.get(f))
            sub = sorted(f for f in set(nx.get("result") or {}) | set(ny.get("result") or {}) if (nx.get("result") or {}).get(f) != (ny.get("result") or {}).get(f)) if "result" in keys else []
            differ.append((k, f"fields {keys} result-keys {sub}"))
print(f"strict: compared {compared} record(s), differ {len(differ)}, committed keys missing from fresh {len(missing)}, fresh keys absent from committed {len(extra)}")
for d in differ[:10]:
    print("  DIFF", d)
for m in missing[:5]:
    print("  MISSING", m)
for e in extra[:5]:
    print("  EXTRA", e)
sys.exit(1 if differ or missing or extra or not compared else 0)
