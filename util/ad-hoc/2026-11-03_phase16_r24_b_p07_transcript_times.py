#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_transcript_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p07: for each named transcript, print its stat (size, times) and, of its records, only the
`type` and `timestamp` keys: the first and last stamped record, counts by type, and the stamped records within a
given window (argv[1]..argv[2], ISO UTC, optional). Never prints any other key or any message content."""

import datetime as dt
import json
import os
import sys
from collections import Counter
from pathlib import Path

PROJ = Path.home() / ".claude" / "projects"
FILES = [
    PROJ / "-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke" / "4aa6f553-1e7b-4d5d-b740-c45dc2894dd3.jsonl",
    PROJ / "-home-pcalnon-Development-python-Juniper-juniper-ml" / "9adbbd54-a80e-40e9-a5ad-6c6099efbf49.jsonl",
    PROJ / "-home-pcalnon-Development-python-Juniper-juniper-ml" / "e58a9d38-6e8a-4742-b9f3-160456daa869.jsonl",
]


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%fZ")


def main():
    lo = sys.argv[1] if len(sys.argv) > 1 else None
    hi = sys.argv[2] if len(sys.argv) > 2 else None
    for f in FILES:
        if not f.exists():
            print(f"{f.name}: absent")
            continue
        st = os.stat(f)
        print(f"== {f.name} size={st.st_size} mtime={utc(st.st_mtime)} ctime={utc(st.st_ctime)}")
        types = Counter()
        stamped = []
        n = 0
        with open(f, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                n += 1
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    types["<unparsed>"] += 1
                    continue
                t = rec.get("type")
                types[t] += 1
                ts = rec.get("timestamp")
                if isinstance(ts, str):
                    stamped.append((ts, t, n))
        print(f"   records={n} types={dict(types)}")
        if stamped:
            s = sorted(stamped)
            print(f"   first stamped: {s[0]}  last stamped: {s[-1]}")
            print(f"   first in file order: {stamped[0]}  last in file order: {stamped[-1]}")
            if lo:
                for ts, t, ln in stamped:
                    if lo <= ts <= (hi or "9999"):
                        print(f"   window: {ts} {t} line={ln}")


if __name__ == "__main__":
    main()
