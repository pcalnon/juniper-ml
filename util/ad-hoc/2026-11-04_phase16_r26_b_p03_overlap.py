#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p03: set overlaps between path lists saved by plain git commands.

Usage: p03_overlap.py <a.txt> <b.txt> [<c.txt> ...]  -- prints the size of each list and of the intersection of the
first with each other, listing the shared paths (at most 40)."""
import sys
from pathlib import Path


def load(p):
    return {ln.strip() for ln in Path(p).read_text(encoding="utf-8").splitlines() if ln.strip()}


def main(argv):
    a = load(argv[1])
    print(f"{argv[1]}: {len(a)}")
    for other in argv[2:]:
        b = load(other)
        both = sorted(a & b)
        print(f"{other}: {len(b)}; shared with first: {len(both)}")
        for p in both[:40]:
            print(f"  {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
