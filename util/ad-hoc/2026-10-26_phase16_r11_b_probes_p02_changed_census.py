#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11B (adversarial on round 10's changes: the removals under the retention ruling, the TMPDIR bound, the leg restart's command, the reaper check, O13 and the G-TMP step) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p02_changed_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11B probe p02: classify this branch's 694 changed paths (f694a450..6a098df8).

Input: branch_name_status.txt (git diff --name-status f694a450 6a098df8), written by a plain git command.
Prints a count per category so the Changed lists (h1025, the PR body draft) can be checked against it.
"""
import re
from collections import Counter, defaultdict
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
rows = [ln.split("\t") for ln in (SCR / "branch_name_status.txt").read_text().splitlines() if ln.strip()]
cats = defaultdict(list)


def cat(path):
    if path.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"):
        return "evidence pacer-merged-live"
    if path.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        return "phase16-port"
    if path.startswith("reports/e2e-canopy-2026-09-02/drafts/"):
        b = path.rsplit("/", 1)[1]
        if b.startswith("lane12"):
            return "drafts: 2026-10-10 briefs"
        if b == "phase12_pr_body_draft.md":
            return "drafts: 2026-10-10 PR body"
        if b == "phase16_pr_body_draft.md":
            return "drafts: phase16 PR body"
        if b.startswith("lane16P"):
            return "drafts: lane16P briefs"
        return "drafts: OTHER " + b
    if path.startswith("reports/e2e-canopy-2026-09-02/consensus/"):
        b = path.rsplit("/", 1)[1]
        if "phase12" in b:
            return "consensus: 2026-10-10"
        if "phase16" in b:
            return "consensus: phase16"
        return "consensus: OTHER " + b
    if path.startswith("prompts/thread-handoff_automated-prompts/"):
        return "handoff " + path.rsplit("/", 1)[1]
    if path.startswith("notes/"):
        return "notes " + path
    if path.startswith("util/ad-hoc/"):
        b = path.rsplit("/", 1)[1]
        if re.match(r"2026-10-10_phase12_ledger_round\d+_corrections\.py$", b):
            return "ad-hoc: 2026-10-10 passes"
        if re.match(r"2026-10-10_phase12_r\d", b):
            return "ad-hoc: 2026-10-10 lane probes"
        if re.match(r"2026-10-2\d_phase16_ledger_round\d+_corrections\.py$", b):
            return "ad-hoc: phase16 round passes"
        if re.match(r"2026-10-2\d_phase16_r\d+_", b):
            m = re.match(r"2026-10-2\d_phase16_r(\d+)_", b)
            return "ad-hoc: phase16 round probes r" + m.group(1)
        if b.startswith("2026-10-26_phase16_orchestrator_"):
            return "ad-hoc: orchestrator helpers"
        if b.startswith("2026-10-10_"):
            return "ad-hoc: 2026-10-10 other (instruments/tools)"
        return "ad-hoc: OTHER " + b
    return "OTHER " + path


for r in rows:
    st, p = r[0], r[-1]
    cats[cat(p)].append((st, p))

for k in sorted(cats):
    sts = Counter(s for s, _ in cats[k])
    print(f"{len(cats[k]):4d}  {dict(sts)}  {k}")
print("TOTAL", len(rows))
print()
for k in sorted(cats):
    if "OTHER" in k or "orchestrator" in k or "phase16 round passes" in k or "2026-10-10 other" in k or "2026-10-10 passes" in k:
        print("==", k)
        for s, p in cats[k]:
            print("   ", s, p)
