#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p11_phase_mentions.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 11: every 'Phase 16' / 'Phase 17' mention in the handoff chain at 486e05ba, with context, so
each can be classed as meaning the port or items 34 and 20. Files: hparent.md, hindex.md, h1025.md, h1021.md,
h1010r11.md, h1010r8.md in this directory.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for name in sys.argv[1:]:
    text = (HERE / name).read_text(encoding="utf-8")
    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        for m in re.finditer(r"Phase 1[67]|phase1[67]", line):
            s = max(0, m.start() - 90)
            e = min(len(line), m.end() + 90)
            print(f"{name}:{i}: …{line[s:e]}…")
