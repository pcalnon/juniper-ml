# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rd_show_block.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork of round 31's pass (re-derivation): print the old and new lines of the built spec's blocks whose comment
contains the given text, each line with its length. Writes nothing.
    python3 -B tmp/phase16-round31/orch/fork_rd/show_block.py <spec> <comment substring>
"""

import sys
from pathlib import Path

want = sys.argv[2]
on = False
for line in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
    if line.startswith("@@ "):
        on = want in line
        if on:
            print(line[:150])
        continue
    if on:
        print(f"({len(line):3}) {line}")
