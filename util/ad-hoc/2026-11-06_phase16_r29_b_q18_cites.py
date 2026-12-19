#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q18_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Find, in the given files (argv[1:]), backticked line cites (`:N` or `:N-M`) whose preceding 90 characters name a
file round 28 changed (the ledger, h1025, the parent, the PR body draft, the archive record, or a bannered round
handoff), joined across line breaks, and print the source line, the named target and the cite."""
import re
import sys
from pathlib import Path

TARGETS = [
    (r"this ledger's|the ledger's|ledger `|ledger:|EVIDENCE\.md", "ledger"),
    (r"h1025's|h1025 `|this file's|this handoff's", "h1025"),
    (r"the parent's|parent `|parent's `|canopy-consolidated\.md", "parent"),
    (r"PR body draft's|pr_body_draft", "prbody"),
    (r"archive record's|probe_archive_runs\.md", "archrec"),
    (r"r25rp|r25f|r26rp|r27rp|round-2[5-7] (?:reports-in|frozen) handoff", "banner-handoff"),
]
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
for f in sys.argv[1:]:
    lines = Path(f).read_text(errors="replace").split("\n")
    text, starts = "", []
    for i, ln in enumerate(lines, 1):
        starts.append((len(text), i))
        text += ln.strip() + " "
    for m in CITE.finditer(text):
        pre = text[max(0, m.start() - 90):m.start()]
        for pat, name in TARGETS:
            hits = list(re.finditer(pat, pre))
            if hits:
                lineno = max(l for o, l in starts if o <= m.start())
                print(f"{Path(f).name}:{lineno}: {name} {m.group(0)} :: ...{pre[-70:]}")
                break
