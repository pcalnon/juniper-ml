#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/home_literal_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each file, print the line numbers holding a home-directory literal (the G5 class: '/home/' + user name), and
the lines holding the G5 tool's marker (a comment naming the rewrite), without printing the lines themselves."""
import sys

LIT = "/home/" + "pcalnon"
for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    lit = [i for i, ln in enumerate(lines, 1) if LIT in ln]
    home = [i for i, ln in enumerate(lines, 1) if "Path.home()" in ln]
    marker = [i for i, ln in enumerate(lines, 1) if "home_path_literal_rewrite" in ln or "G5" in ln]
    print(f"{path.rsplit('/', 1)[-1]}: lines={len(lines)} literal-at={lit} Path.home()-at={home} marker-at={marker}")
