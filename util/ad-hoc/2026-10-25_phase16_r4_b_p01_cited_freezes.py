#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p01_cited_freezes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: pat -> _pat.
"""Lane 16P-R4B probe 01: every freeze commit the ledger's Phases 9-16 cite, against this host's refs.

Reads (all extracted from git objects / plain git output into freeze/):
  ledger.md            git show 45f3281f:notes/...E2E-VALIDATION-EVIDENCE.md
  h_parent.md          git show 45f3281f:prompts/.../HANDOFF_2026-10-03_canopy-consolidated.md
  revlist_all.txt      git rev-list --all
  revlist_remotes.txt  git rev-list --remotes
Prints, per phase, each cited freeze, whether it is reachable from any ref / from a remote-tracking ref,
and whether the parent's A6 table names it (or the range it belongs to).
"""
import re
import sys
from pathlib import Path

D = Path(sys.argv[1] if len(sys.argv) > 1 else ".") / "freeze"
led = (D / "ledger.md").read_text(encoding="utf-8").splitlines()
parent = (D / "h_parent.md").read_text(encoding="utf-8")
allc = set((D / "revlist_all.txt").read_text().split())
rem = set((D / "revlist_remotes.txt").read_text().split())

# phase boundaries
heads = [(i + 1, l) for i, l in enumerate(led) if l.startswith("## Phase ")]


def phase_of(n):
    cur = None
    for ln, l in heads:
        if ln <= n:
            cur = l.split(" — ")[0][3:]
    return cur


a6_start = parent.index("**A6 (ledger item 15")
a6_end = parent.index("**A7 (ledger Phase 9 items")
a6 = parent[a6_start:a6_end]

_pat = re.compile(r"(?:frozen(?: local commit| draft)?|freeze(?:s)?|froze as|round-\d freeze)[^`]{0,40}`([0-9a-f]{8})`")
pat2 = re.compile(r"`([0-9a-f]{8})`")
rows = []
for i, l in enumerate(led, 1):
    if i < 9000:
        continue
    low = l.lower()
    if "frozen" in low or "freeze" in low or "froze" in low:
        for m in pat2.finditer(l):
            rows.append((i, m.group(1)))
# The Phase 12 (10-10 review) list of rounds 2-10 freezes spans two lines: add the continuation line
for i, l in enumerate(led, 1):
    if "`3a929ce9`" in l or "`2df398ec`" in l:
        for m in pat2.finditer(l):
            rows.append((i, m.group(1)))

seen = set()
for i, h in sorted(rows):
    if (i, h) in seen:
        continue
    seen.add((i, h))
    full = [c for c in allc if c.startswith(h)]
    reach = "ANY-REF" if full else "UNREACHABLE"
    on_remote = bool(full) and any(c in rem for c in full)
    in_a6 = h in a6
    print(f"{phase_of(i):10s} ledger:{i:<6d} {h}  {reach:11s} remote={'yes' if on_remote else 'no ':3s} A6={'yes' if in_a6 else 'no'}")
