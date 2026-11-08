#!/usr/bin/env python3
# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30B (adversarial on round 29's changes: O13 and h1025's step 7 with v1.15.13 merged, canopy#788 and the pulls, item 37, the records as corrected, the one-off and the archive record, the banners and r29f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List backticked line cites (`:N` or `:N-M`) in given files with the 70 characters before each, with paragraphs
joined so a cite's antecedent on the previous line is kept. Filters to cites whose preceding context names one of
the given target words (case-insensitive), or prints all with --all.

Usage: p08_cites.py [--all] [--words w1,w2,...] FILE [FILE ...]
"""
import bisect
import re
import sys

args = sys.argv[1:]
show_all = False
words = ["h1025", "parent", "ledger", "banner", "archive record", "pr body", "its `:", "its :", "round-2", "handoff"]
if args and args[0] == "--all":
    show_all = True
    args = args[1:]
if args and args[0] == "--words":
    words = [w.lower() for w in args[1].split(",")]
    args = args[2:]
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
for path in args:
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().split("\n")
    # map each char offset in the joined text back to a line number
    joined = ""
    starts = []
    for i, ln in enumerate(lines, 1):
        starts.append((len(joined), i))
        joined += ln + " "
    offs = [s for s, _ in starts]
    for m in CITE.finditer(joined):
        ctx = joined[max(0, m.start() - 70):m.start()].lower()
        if show_all or any(w in ctx for w in words):
            ln = starts[bisect.bisect_right(offs, m.start()) - 1][1]
            print(f"{path.split('/')[-1]}:{ln}: ...{joined[max(0, m.start() - 70):m.end()]}")
