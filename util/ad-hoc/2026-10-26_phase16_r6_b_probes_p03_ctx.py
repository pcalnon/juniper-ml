#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6B (adversarial on round 5's changes, the provenance refs, the trio and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p03_ctx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6B probe p03: print each line of an extracted file that contains a needle, with
a window of characters around each hit.  Usage: p03_ctx.py <file under ../ext> <width> <needle>...
"""
import sys
from pathlib import Path

EXT = Path(__file__).resolve().parent.parent / "ext"
path = EXT / sys.argv[1]
width = int(sys.argv[2])
needles = sys.argv[3:]
with open(path, encoding="utf-8") as fh:
    for lineno, line in enumerate(fh, 1):
        for nd in needles:
            start = 0
            while True:
                i = line.find(nd, start)
                if i < 0:
                    break
                lo = max(0, i - width)
                hi = min(len(line), i + len(nd) + width)
                print(f"{sys.argv[1]}:{lineno}: …{line[lo:hi].rstrip()}…")
                start = i + len(nd)
