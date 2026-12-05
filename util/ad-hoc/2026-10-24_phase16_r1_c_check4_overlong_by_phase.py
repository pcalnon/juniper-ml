#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check4_overlong_by_phase.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List over-512-char lines of a ledger by the level-2 section they sit in."""
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as fh:
    lines = fh.read().split("\n")
sec = "(preamble)"
out = {}
for i, s in enumerate(lines, 1):
    if s.startswith("## "):
        sec = s[:60]
    if len(s) > 512:
        kind = "header" if s.startswith("**F-") else ("heading" if s.startswith("#") else ("table" if s.startswith("|") else "para"))
        out.setdefault(sec, []).append((i, len(s), kind))
for sec, rows in out.items():
    print(sec)
    for r in rows:
        print("    ", r)
