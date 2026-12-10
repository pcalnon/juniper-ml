#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q16_show_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print line number, length and the first N characters (argv[2]) of chosen lines (argv[3:], ranges a-b allowed) of
a file (argv[1])."""
import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text(errors="replace").split("\n")
n = int(sys.argv[2])
want = []
for a in sys.argv[3:]:
    if "-" in a:
        x, y = a.split("-")
        want += list(range(int(x), int(y) + 1))
    else:
        want.append(int(a))
for i in want:
    if 1 <= i <= len(lines):
        print(f"{i} len={len(lines[i - 1])} : {lines[i - 1][:n]}")
