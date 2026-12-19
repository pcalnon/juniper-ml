#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'short_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: list mid-paragraph short lines: a line followed by a continuation line (same paragraph: not blank,
not a list item, not a heading, not a fence) whose first word would have fit on it within the width.

Usage: python3 short_lines.py <file> <width> [<from> <to>]
"""
import re
import sys
from pathlib import Path

f, width = sys.argv[1], int(sys.argv[2])
lo, hi = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1, 10 ** 9)
lines = Path(f).read_text(encoding="utf-8").splitlines()
start = re.compile(r"^\s*([-*+]|\d+\.)\s|^\s*#|^\s*```|^\s*>|^\s*\|")
for i in range(max(lo, 1) - 1, min(hi, len(lines) - 1)):
    s, nx = lines[i], lines[i + 1]
    if not s.strip() or not nx.strip() or start.match(nx) or nx.strip().startswith("```"):
        continue
    if len(s) > width:
        continue
    w = nx.split()[0]
    if len(s) + 1 + len(w) <= width:
        print(f"{i + 1}: len {len(s)}, next word {w!r} ({len(w)}) would fit :: {s.strip()[-60:]}")
