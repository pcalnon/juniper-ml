# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'approval_ci.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: for one transcript line holding a plain-string `user` record, print whether its string contains
'merge approval granted' ignoring case, and nothing else. Usage: python3 -B approval_ci.py <transcript> <line>
"""

import json
import sys

path, want = sys.argv[1], int(sys.argv[2])
with open(path, encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        if n == want:
            rec = json.loads(raw)
            c = (rec.get("message") or {}).get("content")
            print(f"line {n}: plain string {isinstance(c, str)}; contains 'merge approval granted' ignoring case: {isinstance(c, str) and 'merge approval granted' in c.lower()}")
            break
