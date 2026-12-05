#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'filter_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A: filter a cites_generic.py output to cites whose first line number is at least <min>.

usage: filter_cites.py <output file> <min line> [<max chars of context>]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


mn = int(sys.argv[2])
cut = int(sys.argv[3]) if len(sys.argv) > 3 else 300
for ln in _p16_lines(sys.argv[1], encoding="utf-8"):
    if ln.startswith("=="):
        print(ln.rstrip()[:160])
        continue
    m = re.match(r"\s+:(\d+) `:(\d+)(?:-(\d+))?` (\w+) \| (.*)", ln)
    if m and int(m.group(2)) >= mn:
        print(f"  :{m.group(1)} `:{m.group(2)}{'-' + m.group(3) if m.group(3) else ''}` {m.group(4)} | {m.group(5)[:cut]}")
