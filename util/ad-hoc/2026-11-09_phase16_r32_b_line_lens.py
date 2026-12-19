#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'line_lens.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: print chosen lines' lengths and excerpts, and the file's lines over a width.

Usage: python3 line_lens.py <file> <width> <line> [<line> ...]
"""
import sys
from pathlib import Path

f, width = sys.argv[1], int(sys.argv[2])
lines = Path(f).read_text(encoding="utf-8").splitlines()
for n in map(int, sys.argv[3:]):
    s = lines[n - 1]
    print(f"{Path(f).name}:{n} len={len(s)} next_first_word_len={len(lines[n].split()[0]) if n < len(lines) and lines[n].split() else 0} :: {s[:110]}")
over = [i + 1 for i, s in enumerate(lines) if len(s) > width]
print(f"{Path(f).name}: lines over {width}: {over}")
