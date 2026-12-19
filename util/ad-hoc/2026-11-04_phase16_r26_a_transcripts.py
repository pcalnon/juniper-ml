# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'transcripts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: for each transcript named, print its size and mtime, its records' first and last timestamps and a
count by type, and for each ``user`` record whose message content is a plain string: its line, timestamp, length,
whether ``isCompactSummary`` is true, and whether the string contains ``merge approval granted``. No prompt text is
printed.

Usage: python3 transcripts.py <file.jsonl> ...
"""

import datetime as dt
import json
import os
import sys
from collections import Counter

for path in sys.argv[1:]:
    st = os.stat(path)
    mtime = dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    types, stamps, plain = Counter(), [], []
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                types["<bad json>"] += 1
                continue
            types[rec.get("type")] += 1
            ts = rec.get("timestamp")
            if ts:
                stamps.append((ts, n))
            if rec.get("type") == "user":
                msg = rec.get("message") or {}
                content = msg.get("content") if isinstance(msg, dict) else None
                if isinstance(content, str):
                    plain.append((n, ts, len(content), bool(rec.get("isCompactSummary")), "merge approval granted" in content))
    print(f"== {os.path.basename(path)}: {st.st_size} bytes, mtime {mtime}, {sum(types.values())} records")
    if stamps:
        first, last = min(stamps), max(stamps)
        print(f"   first timestamp {first[0]} (line {first[1]}), last {last[0]} (line {last[1]}); last line's own: {stamps[-1][0]} (line {stamps[-1][1]})")
    print(f"   types: {dict(types)}")
    for n, ts, length, compact, approval in plain:
        print(f"   plain user string: line {n}, {ts}, length {length}, isCompactSummary {compact}, 'merge approval granted' {approval}")
