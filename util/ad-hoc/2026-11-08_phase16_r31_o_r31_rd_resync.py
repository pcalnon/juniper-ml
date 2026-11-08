# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rd_resync.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork of round 31's pass (re-derivation): for each EXACT block of a built spec, compare its old and new lines from
the end backwards and print how many trailing lines the two share (lines the window re-emits unchanged after its last
change: a window that runs past a resync point re-emits them), the first changed line's offset, and the line count of
each side. Writes nothing.
    python3 -B tmp/phase16-round31/orch/fork_rd/resync.py <spec>
"""

import sys
from pathlib import Path

blocks, cur, side = [], None, None
for line in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
    if line.startswith("@@ "):
        cur = {"head": line[3:90], "old": [], "new": []}
        blocks.append(cur)
        side = None
    elif line == "<<<":
        side = "old"
    elif line == ">>>":
        side = "new"
    elif cur is not None and side:
        cur[side].append(line)
for b in blocks:
    old, new = b["old"], b["new"]
    while old and not old[-1]:
        old.pop()
    while new and new and not new[-1]:
        new.pop()
    tail = 0
    while tail < min(len(old), len(new)) and old[-1 - tail] == new[-1 - tail]:
        tail += 1
    head = 0
    while head < min(len(old), len(new)) and old[head] == new[head]:
        head += 1
    print(f"{b['head'][:70]:70} old {len(old):3} new {len(new):3} same-head {head:3} same-tail {tail:3}")
