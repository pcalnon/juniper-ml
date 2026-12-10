#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q12_short_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Hand-break detector: for a file (argv[1]) and width (argv[2]), list line numbers L where line L is followed by a
continuation line of the same paragraph (non-blank, not a new list item, heading, fence or table row) whose first
token would have fit on line L (code spans atomic). Optionally restrict to line numbers argv[3:]."""
import re
import sys
from pathlib import Path

f, w = sys.argv[1], int(sys.argv[2])
only = {int(x) for x in sys.argv[3:]}
lines = Path(f).read_text().split("\n")
TOK = re.compile(r"(?:[^\s`]*`[^`]*`)+[^\s`]*|\S+")
NEW = re.compile(r"^\s*(?:[-*+]\s|\d+\.\s|#|```|\||>?\s*$)")
hits = []
for i in range(len(lines) - 1):
    a, b = lines[i], lines[i + 1]
    if not a.strip() or not b.strip() or NEW.match(b):
        continue
    m = TOK.match(b.lstrip())
    if m and len(a) + 1 + len(m.group(0)) <= w:
        hits.append(i + 1)
sel = [h for h in hits if not only or h in only]
print(Path(f).name, "short-line count", len(hits), "selected", sel if only else hits[:60])
if only:
    print("  asked but not short:", sorted(only - set(hits)))
