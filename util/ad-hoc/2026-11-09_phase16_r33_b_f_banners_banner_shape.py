#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_banners/banner_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B (banners fork) probe: in each handoff's banner (the '>' lines from line 3), the lines with an odd
number of backticks (a code span split across lines), the widest line, and lines shorter than 80 characters that are
not the banner's last line (a hand break).

Usage: python3 banner_shape.py <file.md> [...]
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


for p in sys.argv[1:]:
    lines = _p16_read(p, encoding="utf-8").split("\n")
    i = 2
    while i < len(lines) and lines[i].startswith(">"):
        i += 1
    banner = lines[2:i]
    odd = [k + 3 for k, s in enumerate(banner) if s.count("`") % 2]
    short = [(k + 3, len(s)) for k, s in enumerate(banner[:-1]) if len(s) < 80]
    widest = max(len(s) for s in banner)
    print(p.split("/")[-1], "lines", len(banner), "odd-backtick", odd, "widest", widest, "short", short)
