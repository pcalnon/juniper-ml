#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Intersect path lists: python3 overlap.py <list A> <list B> [...]: prints each later list's overlap with list A."""
import sys
from pathlib import Path

a = set(Path(sys.argv[1]).read_text(encoding="utf-8").split())
for other in sys.argv[2:]:
    b = set(Path(other).read_text(encoding="utf-8").split())
    print(f"{Path(other).name}: {len(b)} paths, {len(a & b)} shared with {Path(sys.argv[1]).name}: {sorted(a & b)}")
