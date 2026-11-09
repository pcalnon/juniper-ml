#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'line_locate.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: print the line numbers at which a pattern occurs in each of several copies of a file.

Usage: python3 line_locate.py <regex> <file> [<file> ...]
Prints, per file, its line count and the matching line numbers with a 100-character excerpt.
"""
import re
import sys
from pathlib import Path

rx = re.compile(sys.argv[1])
for f in sys.argv[2:]:
    lines = Path(f).read_text(encoding="utf-8").splitlines()
    hits = [(i + 1, s.strip()[:100]) for i, s in enumerate(lines) if rx.search(s)]
    print(f"{f}: {len(lines)} lines; hits {hits}")
