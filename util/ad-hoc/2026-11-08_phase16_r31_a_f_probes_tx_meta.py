# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/tx_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each transcript given: its stat (size, mtime, ctime in UTC), line count, first and last timestamps, each record
type's count, every record of type 'relocated' (line, timestamp), the records at any lines asked for (type,
timestamp), and every user record whose message content is a plain string: line, timestamp, length, isCompactSummary,
and whether it contains 'merge approval granted' (exact case) or the same case-insensitively. Prints no message text.

Usage: python3 -B tx_meta.py [--lines N,N,...] <transcript.jsonl> [...]
"""
import datetime as dt
import json
import os
import sys
from collections import Counter


def utc(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%fZ")


args = sys.argv[1:]
want = set()
if args and args[0] == "--lines":
    want = {int(x) for x in args[1].split(",") if x}
    args = args[2:]
for name in args:
    st = os.stat(name)
    print(f"== {os.path.basename(name)} size {st.st_size} mtime {utc(st.st_mtime)} ctime {utc(st.st_ctime)}")
    types = Counter()
    first = last = None
    n = 0
    with open(name, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                types["<bad json>"] += 1
                continue
            t = rec.get("type")
            ts = rec.get("timestamp")
            types[t] += 1
            if ts:
                first = first or ts
                last = ts
            if t == "relocated":
                print(f"   relocated line {n} ts {ts}")
            if n in want:
                print(f"   line {n}: type {t} ts {ts}")
            if t == "user":
                c = (rec.get("message") or {}).get("content")
                if isinstance(c, str):
                    print(f"   user-str line {n} ts {ts} len {len(c)} compact {bool(rec.get('isCompactSummary'))} approval-exact {'merge approval granted' in c} approval-ci {'merge approval granted' in c.lower()}")
    print(f"   lines {n}; first ts {first}; last ts {last}; types {dict(types)}")
