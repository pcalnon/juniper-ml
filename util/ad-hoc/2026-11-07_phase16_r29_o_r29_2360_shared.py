# Archived 2026-11-07: Phase 16 review, round 29, The orchestrator of round 29 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 29's findings, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its short-line check, its building of the round-29 pass, and its hand archives of round 28's one-off and of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r29_2360_shared.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 26 (orchestrator): from an open-PR by-PR path list (``r29_open_pr_paths.py``'s first output), list every PR
other than #2360 that shares a path with it, with the shared paths, newest first, and print the counts. Reads one file,
writes one. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round29/o/r29_2360_shared.py <by-PR path list> <out file>
"""

import sys
from collections import defaultdict

by = defaultdict(set)
with open(sys.argv[1], encoding="utf-8") as fh:
    for line in fh:
        pr, path = line.rstrip("\n").split(" ", 1)
        by[int(pr)].add(path)
mine = by.pop(2360)
shared = {pr: sorted(p & mine) for pr, p in by.items() if p & mine}
paths = sorted(set().union(*shared.values())) if shared else []
with open(sys.argv[2], "w", encoding="utf-8") as fh:
    for pr in sorted(shared, reverse=True):
        fh.write(f"#{pr} {' '.join(shared[pr])}\n")
print("PRs sharing a path with #2360:", len(shared))
print("shared paths:", len(paths), paths)
