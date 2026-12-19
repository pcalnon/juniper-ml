#!/usr/bin/env python3
# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30B (adversarial on round 29's changes: O13 and h1025's step 7 with v1.15.13 merged, canopy#788 and the pulls, item 37, the records as corrected, the one-off and the archive record, the banners and r29f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the given line numbers (or ranges a-b) of a file, with their numbers.

Usage: p02_lines.py FILE 615 638 836-837 1085
"""
import sys

path = sys.argv[1]
with open(path, encoding="utf-8", errors="replace") as fh:
    lines = fh.read().split("\n")
for spec in sys.argv[2:]:
    if "-" in spec:
        a, b = (int(x) for x in spec.split("-"))
    else:
        a = b = int(spec)
    print(f"== {spec}")
    for i in range(a, b + 1):
        print(f"{i}: {lines[i - 1]}")
