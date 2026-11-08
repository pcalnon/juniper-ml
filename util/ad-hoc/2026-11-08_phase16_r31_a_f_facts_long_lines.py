#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/long_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print, for each file, its line count and the line numbers and widths of lines longer than a bound (default 512)."""
import sys

bound = int(sys.argv[1])
for path in sys.argv[2:]:
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    longs = [(i, len(ln)) for i, ln in enumerate(lines, 1) if len(ln) > bound]
    print(f"{path.rsplit('/', 1)[-1]}: lines={len(lines)} over {bound}: {longs}")
