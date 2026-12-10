#!/usr/bin/env python3
# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30B (adversarial on round 29's changes: O13 and h1025's step 7 with v1.15.13 merged, canopy#788 and the pulls, item 37, the records as corrected, the one-off and the archive record, the banners and r29f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_banner_strip.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check that a bannered handoff equals its writer's version plus a banner inserted after line 1.

Usage: p06_banner_strip.py BANNERED WRITER
Prints: the banner's line span (the '> ' block after the title and its blank line), whether
removing that block and one blank line gives the writer's bytes exactly, and the banner's widths.
"""
import sys

with open(sys.argv[1], "rb") as fh:
    b = fh.read().split(b"\n")
with open(sys.argv[2], "rb") as fh:
    w = fh.read().split(b"\n")
# title line 1, blank line 2, banner from line 3 while lines start with b"> " or equal b">"
i = 2
start = i
while i < len(b) and (b[i].startswith(b"> ") or b[i] == b">"):
    i += 1
end = i  # exclusive
print(f"banner lines {start + 1}-{end} ({end - start} lines); next line blank={b[end] == b''}")
widths = [len(x.decode('utf-8')) for x in b[start:end]]
print("banner widths:", widths, "max", max(widths) if widths else None)
stripped = b[:start] + b[end + 1:]
print("stripped == writer:", stripped == w, "lens", len(stripped), len(w))
if stripped != w:
    for k, (x, y) in enumerate(zip(stripped, w), 1):
        if x != y:
            print("first differing line", k)
            break
