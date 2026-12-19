# Archived 2026-11-04: Phase 16 review, round 26, The orchestrator of round 26 (its round-26 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 26's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-26 pass, and its hand archive of the gate scripts) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r26_2360_shared.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 26 (orchestrator): from an open-PR by-PR path list (``r26_open_pr_paths.py``'s first output), list every PR
other than #2360 that shares a path with it, with the shared paths, newest first, and print the counts. Reads one file,
writes one. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round26/o/r26_2360_shared.py <by-PR path list> <out file>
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
