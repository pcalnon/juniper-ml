#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Overlap between two path lists (one per line): prints counts and the shared paths."""
import sys

a_path, b_path = sys.argv[1], sys.argv[2]
with open(a_path, encoding="utf-8") as fh:
    a = {ln.rstrip("\n") for ln in fh if ln.strip()}
with open(b_path, encoding="utf-8") as fh:
    b = {ln.rstrip("\n") for ln in fh if ln.strip()}
shared = sorted(a & b)
print(f"{a_path.rsplit('/', 1)[-1]}={len(a)} {b_path.rsplit('/', 1)[-1]}={len(b)} shared={len(shared)}")
for p in shared:
    print("  ", p)
