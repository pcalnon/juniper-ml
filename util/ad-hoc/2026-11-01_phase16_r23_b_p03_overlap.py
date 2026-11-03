#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23B (adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23B probe 03: intersect path lists (one path per line). Prints each pair's overlap count and members.

Usage: python3 p03_overlap.py <base_list> <other_list> [<other_list> ...]
"""

import sys


def read(p):
    with open(p, "r", encoding="utf-8") as fh:
        return {ln.strip() for ln in fh if ln.strip()}


def main():
    base = read(sys.argv[1])
    print("BASE", sys.argv[1], len(base))
    for other in sys.argv[2:]:
        o = read(other)
        inter = sorted(base & o)
        print("OTHER", other, len(o), "OVERLAP", len(inter))
        for p in inter:
            print("  ", p)


if __name__ == "__main__":
    main()
