#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q08_span_wdiff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Word-diff a span between two anchor strings in two files (whitespace-joined). argv: fileA fileB startAnchor
endAnchor. Prints word counts and any differing words (difflib opcodes)."""
import difflib
import sys
from pathlib import Path


def span(path, a, b):
    t = " ".join(Path(path).read_text(errors="replace").split())
    i = t.index(a)
    j = t.index(b, i) + len(b)
    return t[i:j]


fa, fb, a, b = sys.argv[1:5]
sa, sb = span(fa, a, b).split(), span(fb, a, b).split()
print("words:", len(sa), len(sb))
sm = difflib.SequenceMatcher(a=sa, b=sb, autojunk=False)
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op != "equal":
        print(op, "A:", " ".join(sa[i1:i2]), "| B:", " ".join(sb[j1:j2]))
print("identical" if sa == sb else "differs")
