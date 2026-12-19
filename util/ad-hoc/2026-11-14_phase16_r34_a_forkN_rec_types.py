#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkN/rec_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork N (Lane 16P-R34A): print only the `type` and `timestamp` keys of a transcript's records, for given lines or
for the records whose timestamp falls in a UTC range (the common brief allows these two keys of every record).

usage: rec_types.py <transcript.jsonl> lines <n> [<n> ...]
       rec_types.py <transcript.jsonl> range <from ISO, e.g. 2026-11-09T11:15:00> <to ISO> [<type filter>]
"""
import json
import sys

path, mode = sys.argv[1], sys.argv[2]
want = set(int(x) for x in sys.argv[3:]) if mode == "lines" else None
lo = hi = filt = None
if mode == "range":
    lo, hi = sys.argv[3], sys.argv[4]
    filt = sys.argv[5] if len(sys.argv) > 5 else None
n_out = 0
with open(path, encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        if mode == "lines" and n not in want:
            continue
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            continue
        t, ts = rec.get("type"), rec.get("timestamp")
        if mode == "range":
            if not ts or not (lo <= ts[:19] <= hi):
                continue
            if filt and t != filt:
                continue
        print(f"line {n}: type {t} timestamp {ts}")
        n_out += 1
print(f"# {n_out} records printed")
