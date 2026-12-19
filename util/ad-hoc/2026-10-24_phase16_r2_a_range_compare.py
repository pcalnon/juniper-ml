#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'range_compare.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R2A: compare line ranges between two files.

Usage: range_compare.py OLD NEW a1-a2:b1-b2 [...]
Prints IDENTICAL or the first differing line pair for each range pair.
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


old = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
new = _p16_read(sys.argv[2], encoding="utf-8").split("\n")
for spec in sys.argv[3:]:
    a, b = spec.split(":")
    a1, a2 = (int(x) for x in (a.split("-") if "-" in a else (a, a)))
    b1, b2 = (int(x) for x in (b.split("-") if "-" in b else (b, b)))
    oa, nb = old[a1 - 1 : a2], new[b1 - 1 : b2]
    if oa == nb:
        print(f"{spec}: IDENTICAL ({len(oa)} lines)")
    else:
        print(f"{spec}: DIFFER (len {len(oa)} vs {len(nb)})")
        for i, (x, y) in enumerate(zip(oa, nb)):
            if x != y:
                print(f"   first diff at offset {i}: {x!r} vs {y!r}")
                break
