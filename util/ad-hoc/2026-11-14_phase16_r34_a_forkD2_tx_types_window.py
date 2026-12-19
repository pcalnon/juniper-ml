#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD2/tx_types_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D2 of Lane 16P-R34A: from a session transcript, print each record's line, `type` and `timestamp` (and
nothing else) for records whose timestamp lies in a UTC window; then counts by type in the window.

usage: tx_types_window.py <transcript.jsonl> <from, e.g. 2026-11-09T14:14:00> <to> [--summary]
With --summary only the counts and the first and last record of each type are printed.
"""
import collections
import json
import sys

path, lo, hi = sys.argv[1], sys.argv[2], sys.argv[3]
summary = "--summary" in sys.argv
counts = collections.Counter()
span = {}
with open(path, encoding="utf-8") as fh:
    for ln, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            continue
        ts = rec.get("timestamp")
        if not ts or not (lo <= ts[:19] <= hi):
            continue
        t = rec.get("type")
        counts[t] += 1
        span.setdefault(t, [ln, ts, ln, ts])
        span[t][2], span[t][3] = ln, ts
        if not summary:
            print(f"{ln}\t{t}\t{ts}")
print("counts in window:", dict(counts))
for t, (l1, t1, l2, t2) in span.items():
    print(f"  {t}: first line {l1} {t1}; last line {l2} {t2}")
