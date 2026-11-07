#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q06_joined_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Join each file's lines into paragraphs-with-line-map (whitespace-normalised) and print every match of a regex
(argv[1]) with the starting line number and a window of context. Files are argv[2:]. Context width via env CTX."""
import os
import re
import sys
from pathlib import Path

pat = re.compile(sys.argv[1])
ctx = int(os.environ.get("CTX", "160"))
for f in sys.argv[2:]:
    lines = Path(f).read_text(errors="replace").split("\n")
    text = ""
    starts = []  # (offset, lineno)
    for i, ln in enumerate(lines, 1):
        starts.append((len(text), i))
        text += ln.strip() + " "
    for m in pat.finditer(text):
        off = m.start()
        lineno = max(l for o, l in starts if o <= off)
        s = max(0, off - ctx)
        e = min(len(text), m.end() + ctx)
        print(f"{Path(f).name}:{lineno}: ...{text[s:e]}...")
        print()
