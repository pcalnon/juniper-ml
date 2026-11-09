#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/codeql_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork f_cites: in three copies of a probe (as the lane wrote it, the pre-fix copy, as archived), print
the lines that hold a bare open( outside a with, or the given local names' assignments, so the record's three line
numbers per copy can be checked.

Usage: python3 codeql_lines.py <name_regex> <file> [<file> ...]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


pat = re.compile(sys.argv[1])
for f in sys.argv[2:]:
    L = _p16_read(f, encoding="utf-8").splitlines()
    hits = [(i + 1, ln.strip()[:110]) for i, ln in enumerate(L) if pat.search(ln)]
    print(f.split("/")[-2] + "/" + f.split("/")[-1], hits)
