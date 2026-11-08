# Archived 2026-11-08: Phase 16 review, round 30, The orchestrator of round 30 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 30's findings and of which round-29 tools ran, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on with the banner tool's fix, its citation sweep, its short-line check, its building of the round-30 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r30_2360_shared.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 26 (orchestrator): from an open-PR by-PR path list (``r30_open_pr_paths.py``'s first output), list every PR
other than #2360 that shares a path with it, with the shared paths, newest first, and print the counts. Reads one file,
writes one. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round30/o/r30_2360_shared.py <by-PR path list> <out file>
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
