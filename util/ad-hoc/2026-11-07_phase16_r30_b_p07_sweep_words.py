#!/usr/bin/env python3
# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30B (adversarial on round 29's changes: O13 and h1025's step 7 with v1.15.13 merged, canopy#788 and the pulls, item 37, the records as corrected, the one-off and the archive record, the banners and r29f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_sweep_words.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For one sweep block (by its header timestamp prefix), print booleans for given words in its question text and in
its answer text separately. Prints no text.

Usage: p07_sweep_words.py FILE TS_PREFIX word [word ...]
"""
import sys

path, prefix = sys.argv[1], sys.argv[2]
words = [w.lower() for w in sys.argv[3:]]
blocks = []
cur = None
with open(path, encoding="utf-8", errors="replace") as fh:
    for line in fh:
        if line.startswith("=== "):
            cur = {"hdr": line.split(" session ")[0][4:], "q": "", "a": ""}
            blocks.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith("  Q["):
            cur["q"] += line.lower()
        elif line.startswith("  A"):
            cur["a"] += line.lower()
for b in blocks:
    if b["hdr"].startswith(prefix):
        print(b["hdr"], "Q:", {w: (w in b["q"]) for w in words})
        print(b["hdr"], "A:", {w: (w in b["a"]) for w in words}, "A-len", len(b["a"]))
