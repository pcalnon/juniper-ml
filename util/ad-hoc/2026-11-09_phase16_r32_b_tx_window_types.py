#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'tx_window_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: per transcript, count records by `type` whose `timestamp` falls in each window; print nothing else.

Reads only each record's `type` and `timestamp` keys (the common brief's rule). Prints file name, size, mtime (UTC),
record count, first/last timestamp, and per window the count of records by type, with their first and last
timestamps. No message content is read or printed.

Usage: python3 tx_window_types.py <out_file> <window_start>/<window_end> [...] -- <transcript> [...]
"""
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone

args = sys.argv[1:]
out = args.pop(0)
sep = args.index("--")
windows = [tuple(w.split("/")) for w in args[:sep]]
files = args[sep + 1:]
lines_out = []
for f in files:
    st = os.stat(f)
    mt = datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    n = 0
    first = last = None
    per = {w: Counter() for w in windows}
    per_ts = {w: [] for w in windows}
    with open(f, encoding="utf-8") as fh:
        for ln, raw in enumerate(fh, 1):
            n += 1
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = rec.get("timestamp")
            ty = rec.get("type")
            if not isinstance(ts, str):
                continue
            first = first or ts
            last = ts
            for w in windows:
                if w[0] <= ts < w[1]:
                    per[w][ty] += 1
                    per_ts[w].append((ts, ln, ty))
    lines_out.append(f"{os.path.basename(f)} size={st.st_size} mtime={mt} records={n} first={first} last={last}")
    for w in windows:
        c = per[w]
        tsl = per_ts[w]
        rng = f" first={tsl[0][0]} (line {tsl[0][1]}, {tsl[0][2]}) last={tsl[-1][0]} (line {tsl[-1][1]}, {tsl[-1][2]})" if tsl else ""
        lines_out.append(f"    window {w[0]}..{w[1]}: {sum(c.values())} records {dict(c)}{rng}")
with open(out, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines_out) + "\n")
print("\n".join(lines_out))
