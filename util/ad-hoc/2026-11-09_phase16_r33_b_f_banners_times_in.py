#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_banners/times_in.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B (banners fork) probe: for each time token, the lines of a text file that hold it.

Usage: python3 times_in.py <file> <offset-of-first-line> <token> [<token> ...]
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


path, off = sys.argv[1], int(sys.argv[2])
lines = _p16_read(path, encoding="utf-8").splitlines()
for tok in sys.argv[3:]:
    hits = [i + off for i, s in enumerate(lines) if tok in s]
    print(f"{tok}: {hits if hits else 'ABSENT'}")
