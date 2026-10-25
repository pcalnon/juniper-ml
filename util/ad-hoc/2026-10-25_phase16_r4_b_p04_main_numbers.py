#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p04_main_numbers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 04: do main's added lines since f694a450 state a number this branch states?

Input: freeze/gh_main_patches.txt (the compare API's per-file patches, each introduced by "@@FILE <path>").
Scans ADDED lines ("+", not "+++") for this arc's numbering terms: a canopy E2E phase, the ledger's item numbers
33-40, finding ids F-CANOPY-069..079, the triage tuples (80/63, 86/64, 86/65), O18, Lane A, canopy#731..#763, the
2026-10-10 local Phase 12, and the handoff file names of this chain. Prints file, term and a trimmed line.
"""
import re
import sys
from pathlib import Path

D = Path(sys.argv[1])
text = (D / "freeze/gh_main_patches.txt").read_text(encoding="utf-8", errors="replace")
terms = [
    (r"canopy[- ]e2e|E2E[- ]VALIDATION[- ]EVIDENCE|E2E validation", "arc"),
    (r"\bPhase 1[2-8]\b", "phase"),
    (r"\bitems? (3[3-9]|40)\b", "item"),
    (r"F-CANOPY-0(69|7\d)", "finding"),
    (r"\b(80|86) ?/ ?6[3-5] ?/", "triage"),
    (r"\bO18\b|\bO17\b", "owner-q"),
    (r"canopy#7(3[1-9]|[4-6]\d)", "canopy-pr"),
    (r"HANDOFF_2026-10-(03_canopy|03_INDEX|21_canopy|25_canopy|10_canopy)", "chain-file"),
    (r"\bP2\b.{0,40}(canopy|Lane A)", "P2-row"),
]
cur = None
hits = 0
for ln in text.splitlines():
    if ln.startswith("@@FILE "):
        cur = ln[7:]
        continue
    if not ln.startswith("+") or ln.startswith("+++"):
        continue
    for pat, tag in terms:
        m = re.search(pat, ln)
        if m:
            hits += 1
            s = ln[max(0, m.start() - 140): m.end() + 160]
            print(f"[{tag}] {cur}: ...{s}...")
            break
print("hits:", hits)
