# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rd_rec_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork of round 31's pass (re-derivation): print, for a transcript, the line number, type and timestamp of every
record whose type is in the given set (default: relocated), and the total line count; never a record's content.
    python3 -B tmp/phase16-round31/orch/fork_rd/rec_types.py <transcript.jsonl> [type ...]
"""

import json
import sys

path, types = sys.argv[1], set(sys.argv[2:]) or {"relocated"}
n = 0
with open(path, encoding="utf-8", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if rec.get("type") in types:
            print(n, rec.get("type"), rec.get("timestamp"))
print(f"lines: {n}")
