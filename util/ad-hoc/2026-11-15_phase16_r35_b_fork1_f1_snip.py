#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_snip.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): print snippets around a needle in a file, skipping any snippet holding '@'.

Usage: python3 -I f1_snip.py <file> <needle> [<width>]
"""
import sys
from pathlib import Path

path, needle = sys.argv[1], sys.argv[2]
width = int(sys.argv[3]) if len(sys.argv) > 3 else 120
for no, line in enumerate(Path(path).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
    start = 0
    while True:
        i = line.find(needle, start)
        if i < 0:
            break
        snip = line[max(0, i - width): i + len(needle) + width]
        if "@" not in snip:
            print(f"{no}: …{snip}…")
        start = i + 1
