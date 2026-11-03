#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p05: overlap of the open PRs' paths (and main's paths since f694a450) with the branch's paths.

Usage: p05_overlap.py <branch_paths.txt> <main_paths.txt> <pr files...>
"""

import collections
import sys
from pathlib import Path


def load(p):
    return [ln.strip() for ln in Path(p).read_text().splitlines() if ln.strip()]


def main():
    branch = set(load(sys.argv[1]))
    main_paths = set(load(sys.argv[2]))
    counts = collections.Counter()
    allp = []
    for f in sys.argv[3:]:
        ps = load(f)
        allp += ps
        counts.update(ps)
        print(f"{Path(f).name}: {len(ps)} paths, overlap with branch: {sorted(set(ps) & branch)}")
    print(f"counted by PR: {len(allp)}, distinct: {len(set(allp))}")
    print("in more than one PR:", sorted(p for p, c in counts.items() if c > 1))
    print(f"main since f694a450: {len(main_paths)} paths, overlap with branch: {sorted(main_paths & branch)}")


if __name__ == "__main__":
    main()
