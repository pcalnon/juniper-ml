#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_qg5/sweep_sets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork probe: compare the call set (timestamp + session) of earlier kept ask-sweep outputs with a later
default-keyword run's calls up to each earlier file's time.

Usage: python3 sweep_sets.py <reference.txt> <earlier.txt>=<ISO time cutoff> [...]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()



def calls(path):
    out = []
    for raw in _p16_lines(path, encoding="utf-8", errors="replace"):
        m = re.match(r"=== (\S+) session (\S+)", raw)
        if m:
            out.append((m.group(1), m.group(2)))
    return out


ref = calls(sys.argv[1])
for spec in sys.argv[2:]:
    path, cutoff = spec.split("=")
    mine = set(calls(path))
    want = {c for c in ref if c[0] < cutoff}
    print(f"{path}: {len(mine)} listed; reference up to {cutoff}: {len(want)}; equal: {mine == want}")
    for c in sorted(mine - want):
        print("   only in earlier:", c)
    for c in sorted(want - mine):
        print("   only in reference:", c)
