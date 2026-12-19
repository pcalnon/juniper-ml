#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p05_plan_p2.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 05: the consolidated development plan's statements about this arc, at main and at f694a450.

Inputs: freeze/plan_main.md (gh api contents ?ref=main, raw) and freeze/plan_f694.md (git show f694a450:...).
Prints each line that names the canopy E2E arc's numbering (ledger phases 12-18, F-CANOPY-069..079, canopy-e2e
branches, Lane A, the P2 path), marking whether the same line is present at the base.
"""
import re
import sys
from pathlib import Path

D = Path(sys.argv[1]) / "freeze"
main = (D / "plan_main.md").read_text(encoding="utf-8").splitlines()
base = set((D / "plan_f694.md").read_text(encoding="utf-8").splitlines())
pat = re.compile(r"ledger's Phase 1[2-8]|\bPhase 1[2-8]\b.{0,30}(ledger|canopy)|F-CANOPY-0(69|7\d)|canopy-e2e|E2E-VALIDATION-EVIDENCE|\bLane A\b|items? 3[3-9]\b|86 ?/ ?6[45]|80 ?/ ?6[34]")
for i, ln in enumerate(main, 1):
    m = pat.search(ln)
    if m:
        s = ln[max(0, m.start() - 200): m.end() + 260]
        print(f"main:{i} {'(same at base)' if ln in base else '(NEW since base)'} ...{s}...")
