#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'show.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print line ranges of a file: show.py FILE START-END [START-END ...] [--cut N]"""
import sys

args = sys.argv[1:]
cut = None
if "--cut" in args:
    i = args.index("--cut")
    cut = int(args[i + 1])
    del args[i:i + 2]
path = args[0]
with open(path, encoding="utf-8", errors="replace") as fh:
    lines = fh.read().split("\n")
for r in args[1:]:
    a, b = (int(x) for x in r.split("-"))
    print(f"=== {path}:{a}-{b}")
    for n in range(a, min(b, len(lines)) + 1):
        s = lines[n - 1]
        if cut and len(s) > cut:
            s = s[:cut] + f" …[{len(s)}]"
        print(f"{n:6d}|{s}")
