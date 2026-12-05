# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_transcript_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: the three round-23 sessions' transcripts' names, sizes, mtimes, and of each record only its
``type`` and ``timestamp`` keys (as the common brief allows): first and last timestamps, the count per type, and the
first and last timestamps per type. Prints nothing else of any record.

Usage: python3 p04_transcript_times.py <jsonl> [<jsonl> ...]
"""

import json
import os
import sys
from datetime import datetime, timezone


def main():
    for path in sys.argv[1:]:
        st = os.stat(path)
        mt = datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%fZ")
        print(f"== {os.path.basename(path)} size {st.st_size} mtime {mt}")
        first = last = None
        per = {}
        n = bad = 0
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                n += 1
                try:
                    rec = json.loads(line)
                except ValueError:
                    bad += 1
                    continue
                typ = rec.get("type")
                ts = rec.get("timestamp")
                d = per.setdefault(typ, [0, None, None])
                d[0] += 1
                if ts:
                    if first is None or ts < first[0]:
                        first = (ts, typ, n)
                    if last is None or ts > last[0]:
                        last = (ts, typ, n)
                    if d[1] is None or ts < d[1]:
                        d[1] = ts
                    if d[2] is None or ts > d[2]:
                        d[2] = ts
        print(f"   records {n} (unparsed {bad}); first ts {first}; last ts {last}")
        for typ, (cnt, a, b) in sorted(per.items(), key=lambda kv: str(kv[0])):
            print(f"   type {typ!s:24s} {cnt:6d}  first {a}  last {b}")


if __name__ == "__main__":
    main()
