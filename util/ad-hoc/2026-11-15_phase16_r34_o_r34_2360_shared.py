# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_2360_shared.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 26 (orchestrator): from an open-PR by-PR path list (``r34_open_pr_paths.py``'s first output), list every PR
other than #2360 that shares a path with it, with the shared paths, newest first, and print the counts. Reads one file,
writes one. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_2360_shared.py <by-PR path list> <out file>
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
