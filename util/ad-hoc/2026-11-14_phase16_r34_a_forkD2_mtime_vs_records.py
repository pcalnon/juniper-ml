#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD2/mtime_vs_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D2 of Lane 16P-R34A: for each file in a directory, print its UTC mtime and the transcript records (line,
`type`, `timestamp` only) whose timestamp lies within <window> seconds of it, so a file's last write can be tied to
a tool call's time without reading any record's content.

usage: mtime_vs_records.py <transcript.jsonl> <dir> [<window seconds, default 1.5>]
"""
import datetime as dt
import json
import os
import sys

tx, d = sys.argv[1], sys.argv[2]
win = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
recs = []
with open(tx, encoding="utf-8") as fh:
    for ln, raw in enumerate(fh, 1):
        try:
            r = json.loads(raw)
        except json.JSONDecodeError:
            continue
        ts = r.get("timestamp")
        if ts:
            t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
            recs.append((t, ln, r.get("type"), ts))
for name in sorted(os.listdir(d)):
    p = os.path.join(d, name)
    if not os.path.isfile(p):
        continue
    m = os.stat(p).st_mtime
    ms = dt.datetime.fromtimestamp(m, dt.timezone.utc).strftime("%H:%M:%S.%f")[:-3] + "Z"
    near = [(ln, ty, ts[11:]) for t, ln, ty, ts in recs if abs(t - m) <= win]
    later_same = ""
    print(f"{name}: mtime {ms}; records within {win}s: {near}{later_same}")
