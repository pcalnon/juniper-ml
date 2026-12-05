#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/long_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork f_cites: print the line numbers and lengths (characters) of lines over a width, and optionally
the length of given lines.

Usage: python3 long_lines.py <file> <width> [line ...]
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


L = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
w = int(sys.argv[2])
print("over", w, [(i + 1, len(x)) for i, x in enumerate(L) if len(x) > w])
for a in sys.argv[3:]:
    k = int(a)
    print(f"line {k}: {len(L[k - 1])} chars")
