#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q07_header_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each file in argv[1:], print the length of its first five lines and any 'round N' phrase each holds (the
round words only), never the lines themselves."""
import re
import sys
from pathlib import Path

for f in sys.argv[1:]:
    lines = Path(f).read_text(errors="replace").split("\n")[:5]
    lens = [len(x) for x in lines]
    rounds = [re.findall(r"[Rr]ound \d+", x) for x in lines]
    print(Path(f).name, "lens", lens, "round words by line", rounds)
