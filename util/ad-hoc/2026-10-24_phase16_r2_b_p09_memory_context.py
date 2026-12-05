#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p09_memory_context.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 09: print the context of each 'Phase 16' mention in the canopy arc's auto-memory file, to judge
whether the handoff's claimed memory update uses the ledger's numbering. Read-only. Prints no secrets: the file is
the project's own arc notes; any email-like token is masked before printing.
"""
import re
from pathlib import Path

P = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/memory/project_canopy_e2e_validation_arc_2026-08-08.md"
text = P.read_text(encoding="utf-8")
mask = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
for m in re.finditer(r"Phase 1[67]", text):
    s = max(0, m.start() - 160)
    e = min(len(text), m.end() + 260)
    print("----", m.start())
    print(mask.sub("<email>", text[s:e]).replace("\n", " | "))
