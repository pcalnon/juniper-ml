#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'cmp_trees.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A: byte-compare named files (or every file) of two roots.

usage: cmp_trees.py <root a> <root b> [<path> ...]
With no path, compares every file under root a with its counterpart under root b and lists files only in one.
"""
import filecmp
import os
import sys

a, b = sys.argv[1], sys.argv[2]
paths = sys.argv[3:]
if not paths:
    seen = set()
    for root, _d, files in os.walk(a):
        for f in files:
            seen.add(os.path.relpath(os.path.join(root, f), a))
    other = set()
    for root, _d, files in os.walk(b):
        for f in files:
            other.add(os.path.relpath(os.path.join(root, f), b))
    for p in sorted(seen - other):
        print("ONLY IN A", p)
    for p in sorted(other - seen):
        print("ONLY IN B", p)
    paths = sorted(seen & other)
eq = ne = 0
for p in paths:
    pa, pb = os.path.join(a, p), os.path.join(b, p)
    if not (os.path.exists(pa) and os.path.exists(pb)):
        print("MISSING", p, os.path.exists(pa), os.path.exists(pb))
        ne += 1
        continue
    same = filecmp.cmp(pa, pb, shallow=False)
    eq += same
    ne += not same
    print("EQUAL " if same else "DIFFER", p, os.path.getsize(pa), os.path.getsize(pb))
print(f"equal {eq}, differing {ne}")
