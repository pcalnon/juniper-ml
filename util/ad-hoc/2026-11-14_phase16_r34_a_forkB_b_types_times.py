#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_types_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A fork B: for one transcript, print the line count, the last record's `type` and `timestamp`, the
last record that carries a timestamp, and, for each line number given, that record's `type` and `timestamp` keys.
Prints no other key and no text.

usage: b_types_times.py <transcript.jsonl> [<line> ...]
"""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path = sys.argv[1]
want = {int(a) for a in sys.argv[2:]}
n = 0
last = None
last_ts = None
first_ts = None
for n, line in enumerate(_p16_lines(path, encoding="utf-8", errors="replace"), 1):
    try:
        rec = json.loads(line)
    except ValueError:
        rec = {"type": "unparsed"}
    last = (n, rec.get("type"), rec.get("timestamp"))
    if rec.get("timestamp"):
        last_ts = last
        if first_ts is None:
            first_ts = last
    if n in want:
        print("line", n, rec.get("type"), rec.get("timestamp"))
print("lines", n)
print("first record with a timestamp", first_ts)
print("last record", last)
print("last record with a timestamp", last_ts)
