#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/tx_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33B fork f_cites: of a session transcript (JSONL), print ONLY: its line count, the count of each record
`type`, the last line whose `type` is 'relocated', and for the line numbers given, each record's `type` and
`timestamp`. Nothing else of any record is printed.

Usage: python3 tx_types.py <transcript.jsonl> [line ...]
"""
import collections
import json
import sys

path = sys.argv[1]
want = {int(x) for x in sys.argv[2:]}
types = collections.Counter()
last_reloc = None
n = 0
picked = {}
with open(path, encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except ValueError:
            types["<unparsable>"] += 1
            continue
        t = rec.get("type") if isinstance(rec, dict) else None
        types[str(t)] += 1
        if t == "relocated":
            last_reloc = n
        if n in want:
            picked[n] = (t, rec.get("timestamp") if isinstance(rec, dict) else None)
print("lines", n)
print("types", dict(types))
print("last relocated line", last_reloc)
for k in sorted(picked):
    print(f"line {k}: type={picked[k][0]} timestamp={picked[k][1]}")
