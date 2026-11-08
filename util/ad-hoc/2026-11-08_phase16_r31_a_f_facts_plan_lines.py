#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/plan_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare named lines of two plan copies: print whether old line N's text equals new line M's text, with a short
prefix of each, and find where each old line's text sits in the new copy."""
import sys

old_path, new_path = sys.argv[1], sys.argv[2]
pairs = [tuple(int(x) for x in p.split(":")) for p in sys.argv[3:]]
with open(old_path, encoding="utf-8") as fh:
    old = fh.read().splitlines()
with open(new_path, encoding="utf-8") as fh:
    new = fh.read().splitlines()
for o, n in pairs:
    ot, nt = old[o - 1], new[n - 1]
    where = [i + 1 for i, ln in enumerate(new) if ln == ot]
    print(f"old :{o} -> new :{n} equal={ot == nt} old-text-found-at={where} | old[:90]={ot[:90]!r}")
