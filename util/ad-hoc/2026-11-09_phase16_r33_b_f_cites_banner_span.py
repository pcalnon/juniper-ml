#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/banner_span.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed; dropped import(s): re (from `import re`).
"""Lane 16P-R33B fork f_cites: print the SUPERSEDED banner of a handoff (from its first '> ' line after the title to
the line before '**Written**'), with line numbers, and every backticked line cite in it.

Usage: python3 banner_span.py <handoff.md>
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


L = _p16_read(sys.argv[1], encoding="utf-8").splitlines()
start = next(i for i, ln in enumerate(L) if ln.startswith(">"))
end = next(i for i, ln in enumerate(L) if ln.startswith("**Written**"))
print(f"banner lines {start + 1}-{end} (Written at {end + 1})")
for i in range(start, end):
    print(f"{i + 1}: {L[i]}")
