#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9B (adversarial on round 8's changes: the guard check, O13 and the /tmp writes, item 35's guards, A9 and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_changed_list_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9B probe 07: census of `git diff --name-status f694a450 76d5f2c7` (saved), against the counts h1025's
Changed list and the PR body draft give. Prints counts by group and every path no group claims. Writes nothing."""
import re
import sys
from collections import defaultdict
from pathlib import Path

D = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round9/lane16PR9B"
rows = [l.split("\t", 1) for l in (D / "branch_namestatus.txt").read_text().split("\n") if l]
groups = defaultdict(list)
for st, p in rows:
    n = p.split("/")[-1]
    if p.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"):
        g = "pacer-merged-live"
    elif p.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        g = "phase16-port"
    elif p.startswith("reports/e2e-canopy-2026-09-02/drafts/"):
        g = "drafts:lane16P" if n.startswith("lane16P") else ("drafts:2026-10-10 briefs" if re.match(r"lane1[0-2]", n) is None and n.startswith("lane") else "drafts:other")
        if re.match(r"lane12", n):
            g = "drafts:lane12 (2026-10-10 briefs)"
    elif p.startswith("reports/e2e-canopy-2026-09-02/consensus/"):
        g = "consensus:phase16" if "phase16" in n else "consensus:other"
    elif p.startswith("prompts/"):
        g = "prompts"
    elif p.startswith("notes/"):
        g = "notes"
    elif p.startswith("util/ad-hoc/"):
        if re.match(r"2026-10-1\d_phase12_r\d+[a-z]?\d*_", n) or re.match(r"2026-10-1\d_phase12_r\d", n):
            g = "util:2026-10-10 lane probes (phase12_r*)"
        elif re.match(r"2026-10-2[4-6]_phase16_r\d+_", n):
            g = "util:phase16 round probes"
        elif re.match(r"2026-10-2[4-6]_phase16_ledger_round\d+_corrections\.py", n):
            g = "util:phase16 round passes"
        elif n.startswith("2026-10-26_phase16_orchestrator_"):
            g = "util:orchestrator gate helpers"
        elif "phase12" in n and ("corrections" in n or "pass" in n):
            g = "util:2026-10-10 passes"
        else:
            g = "util:other " + st
    else:
        g = "other " + st
    groups[g].append((st, p))
for g in sorted(groups):
    sts = defaultdict(int)
    for st, _ in groups[g]:
        sts[st] += 1
    print(f"{g}: {len(groups[g])} {dict(sts)}")
print("--- util:other and prompts/notes/other members")
for g in sorted(groups):
    if g.startswith(("util:other", "prompts", "notes", "other", "drafts:other", "consensus:other")):
        for st, p in groups[g]:
            print(f"  [{g}] {st} {p}")
print(f"TOTAL {len(rows)} A={sum(1 for s, _ in rows if s == 'A')} M={sum(1 for s, _ in rows if s == 'M')}")
sys.exit(0)
