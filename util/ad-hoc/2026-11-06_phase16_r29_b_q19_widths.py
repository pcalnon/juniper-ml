#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q19_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each file (argv[2:]), list lines longer than argv[1] characters, skipping line 1 (the title) and lines
inside fenced code blocks; print line number and length only."""
import sys
from pathlib import Path

w = int(sys.argv[1])
for f in sys.argv[2:]:
    fence = False
    over = []
    for i, ln in enumerate(Path(f).read_text(errors="replace").split("\n"), 1):
        if ln.lstrip().startswith("```"):
            fence = not fence
            continue
        if i == 1 or fence:
            continue
        if len(ln) > w:
            over.append((i, len(ln)))
    print(Path(f).name, "over", w, ":", over[:30], "count", len(over))
