#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q11_greedy.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Greedy-tightness check of a wrapped block, code spans atomic. argv: file first_line last_line width. The block's
first line may carry a list marker; continuation lines carry a common prefix (spaces or '> '). For each line but the
last, report when the next line's first token (a code span with its trailing punctuation counts as one token) would
have fit on it, and every line over width."""
import re
import sys
from pathlib import Path

f, a, b, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
lines = Path(f).read_text().split("\n")[a - 1:b]
cont = re.match(r"^(\s*(?:>\s)?)", lines[1]).group(1) if len(lines) > 1 else ""
TOK = re.compile(r"(?:[^\s`]*`[^`]*`)+[^\s`]*|\S+")
issues = 0
for i, ln in enumerate(lines):
    if len(ln) > w:
        print(f"line {a + i}: over width ({len(ln)})")
        issues += 1
    if ln.count("`") % 2:
        print(f"line {a + i}: odd backtick count (split code span)")
        issues += 1
    if i + 1 < len(lines):
        nxt = lines[i + 1][len(cont):]
        m = TOK.match(nxt)
        first = m.group(0) if m else ""
        if first and len(ln) + 1 + len(first) <= w:
            print(f"line {a + i}: next token {first!r} fits ({len(ln)} + 1 + {len(first)} <= {w})")
            issues += 1
print("lines", len(lines), "issues", issues)
