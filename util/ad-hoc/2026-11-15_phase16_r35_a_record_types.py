# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'record_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: print each record's line, `type` and `timestamp` (and nothing else) for a transcript's lines from
<first> on; then the line count, the last line holding a timestamp, and the last line whose type is given.
Usage: python3 -B record_types.py <transcript.jsonl> <first line> [type to locate]
"""

import json
import sys

path, first = sys.argv[1], int(sys.argv[2])
want = sys.argv[3] if len(sys.argv) > 3 else None
last_ts, last_want, n = None, None, 0
with open(path, encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            print(n, "UNPARSABLE")
            continue
        t, ts = rec.get("type"), rec.get("timestamp")
        if ts:
            last_ts = (n, ts)
        if want and t == want:
            last_want = n
        if n >= first:
            print(n, t, ts)
print(f"lines {n}; last timed record {last_ts}; last {want!r} record at line {last_want}")
