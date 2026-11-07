#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'plan_o13_now.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re (from `import re`).
"""In the plan at a revision, find O13's three places (the O13 decision line, the "Who pulls ..." line in the trio-stop
paragraph and the A5 row) and print each one's line number and its O13 words, to see whether they are narrowed to the
four primaries.

    python3 plan_o13_now.py <plan file>
"""
import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
for i, ln in enumerate(lines, 1):
    if ln.startswith("- **O13, who pulls the primaries"):
        print(f":{i} decision: {ln[:260]}")
    if "Who pulls the" in ln and "trio-stop" in ln:
        k = ln.find("Who pulls the")
        print(f":{i} trio-stop: {ln[k:k + 300]}")
    if ln.startswith("| A5 |"):
        k = ln.find("O13 (")
        print(f":{i} A5: {ln[k:k + 330]}")
    if ln.lstrip().startswith("- **O13 narrowed**"):
        print(f":{i} narrowed note: {ln.strip()[:240]}")
