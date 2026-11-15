#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'line_map_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R34A: for each cited range of a file at the branch (f694a450's blob) and its claimed place on main,
say whether the two ranges hold the same lines, and print the first line of each.

usage: line_map_check.py <branch file> <main file> <a-b>=<c-d> [...]
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


old = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
new = _p16_read(sys.argv[2], encoding="utf-8").split("\n")


def rng(s):
    a, _, b = s.partition("-")
    return int(a), int(b or a)


for spec in sys.argv[3:]:
    l, r = spec.split("=")
    (a, b), (c, d) = rng(l), rng(r)
    same = old[a - 1:b] == new[c - 1:d]
    stale = old[a - 1:b] == new[a - 1:b]
    print(f":{l} -> :{r}: same lines {same}; main's own :{l} equal to the branch's {stale}")
    print(f"    branch :{a} {old[a - 1][:110]!r}")
    print(f"    main   :{c} {new[c - 1][:110]!r}")
    if not stale:
        print(f"    main   :{a} {new[a - 1][:110]!r}")
