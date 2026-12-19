#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'sub_worddiff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A: print, for each substitution of the round-1 pass, the words it adds and removes.

Loads the pass (a copy in this directory) as a module without running main(), then word-diffs old vs new.
Usage: python3 -I sub_worddiff.py <pass.py> > out.txt
"""
import difflib
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("passmod", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

for k, (path, old, new) in enumerate(mod.SUBS):
    ow, nw = old.split(), new.split()
    sm = difflib.SequenceMatcher(a=ow, b=nw, autojunk=False)
    print(f"===== SUB {k}  {path.split('/')[-1]}")
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if i2 > i1:
            print(f"  - {' '.join(ow[i1:i2])}")
        if j2 > j1:
            print(f"  + {' '.join(nw[j1:j2])}")
