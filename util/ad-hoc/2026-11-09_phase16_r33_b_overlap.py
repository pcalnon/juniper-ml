#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R33B probe: the intersection of two path lists (one path per line), with counts.

Usage: python3 overlap.py <a.txt> <b.txt>
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


a = {ln.strip() for ln in _p16_lines(sys.argv[1], encoding="utf-8") if ln.strip()}
b = {ln.strip() for ln in _p16_lines(sys.argv[2], encoding="utf-8") if ln.strip()}
both = sorted(a & b)
print(f"a {len(a)} b {len(b)} shared {len(both)}")
for p in both[:50]:
    print("  ", p)
