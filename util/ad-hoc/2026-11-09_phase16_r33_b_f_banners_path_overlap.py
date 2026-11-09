#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_banners/path_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B (banners fork) probe: the paths two `git diff --name-status` listings share, and the M rows of the first.

Usage: python3 path_overlap.py <first name-status> <second name-status>
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()



def paths(p):
    out = {}
    for ln in _p16_lines(p, encoding="utf-8"):
        parts = ln.rstrip("\n").split("\t")
        if len(parts) >= 2:
            out[parts[-1]] = parts[0]
    return out


a, b = paths(sys.argv[1]), paths(sys.argv[2])
print("first", len(a), "second", len(b), "shared", sorted(set(a) & set(b)))
print("first's M rows", sorted(k for k, v in a.items() if v == "M"))
