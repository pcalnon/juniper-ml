#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q13_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Categorise the branch's changed paths (argv[1], one per line) and the name-status list (argv[2]) and print the
counts per category, every handoff path, and any path in no category."""
import re
import sys
from collections import Counter
from pathlib import Path

paths = [p for p in Path(sys.argv[1]).read_text().split("\n") if p]
status = {}
for ln in Path(sys.argv[2]).read_text().split("\n"):
    if ln:
        s, p = ln.split("\t", 1)
        status[p] = s
cats = Counter()
other = []
handoffs = []
for p in paths:
    if p == "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md":
        cats["ledger"] += 1
    elif p.startswith("prompts/thread-handoff_automated-prompts/"):
        cats["handoffs"] += 1
        handoffs.append((status.get(p, "?"), p.rsplit("/", 1)[1]))
    elif p.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"):
        cats["pacer-merged-live"] += 1
    elif p.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        cats["phase16-port"] += 1
    elif p.startswith("reports/e2e-canopy-2026-09-02/drafts/"):
        cats["drafts"] += 1
    elif p.startswith("reports/e2e-canopy-2026-09-02/consensus/"):
        cats["consensus"] += 1
    elif p.startswith("util/ad-hoc/"):
        cats["util/ad-hoc"] += 1
    else:
        other.append(p)
print(dict(cats), "total", sum(cats.values()), "other", len(other))
for o in other:
    print("  OTHER", o)
print("status counts", Counter(status.values()))
rh = [h for h in handoffs if re.search(r"canopy-phase16-round", h[1])]
print("round handoffs", len(rh))
for s, h in handoffs:
    if not re.search(r"canopy-phase16-round", h):
        print("  other handoff", s, h)
