#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q02_intersect.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the size of each of two path lists and their intersection."""
import sys
from pathlib import Path

a = set(Path(sys.argv[1]).read_text().split("\n")) - {""}
b = set(Path(sys.argv[2]).read_text().split("\n")) - {""}
print(len(a), len(b), "shared:", len(a & b))
for p in sorted(a & b):
    print("  ", p)
