#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'fi_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R2A: print the shape of a failure-injection JSON (keys, list lengths), two levels deep, then each
injection record's scalar fields."""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


d = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))


def shape(o, depth=0, maxd=3, pre=""):
    if depth > maxd:
        return
    if isinstance(o, dict):
        for k, v in o.items():
            t = type(v).__name__
            ln = f" len={len(v)}" if isinstance(v, (list, dict, str)) else ""
            val = f" = {v!r}"[:120] if not isinstance(v, (list, dict)) else ""
            print(f"{pre}{k}: {t}{ln}{val}")
            shape(v, depth + 1, maxd, pre + "  ")
    elif isinstance(o, list) and o:
        print(f"{pre}[0]:")
        shape(o[0], depth + 1, maxd, pre + "  ")


shape(d)
