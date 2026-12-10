#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkN/show_top.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork N (Lane 16P-R34A): print the first lines of a file with line numbers and lengths, indentation visible.

usage: show_top.py <file> <first> <last>
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
lines = _p16_read(path, encoding="utf-8").split("\n")
for i in range(a, min(b, len(lines)) + 1):
    ln = lines[i - 1]
    print(f"{i:4d} [{len(ln):3d}] {ln}")
