#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6B (adversarial on round 5's changes, the provenance refs, the trio and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p09_changed_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6B probe p09: categorise `git diff --name-status f694a450 78e5fd8f` (../branch_name_status.txt)
into the groups h1025's "Changed by this session" and the PR body draft's Files list name, and count each.
"""
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = []
with open(ROOT / "branch_name_status.txt", encoding="utf-8") as fh:
    for ln in fh:
        st, path = ln.rstrip("\n").split("\t", 1)
        rows.append((st, path))

print("total paths:", len(rows), "| by status:", dict(sorted(((s, sum(1 for r in rows if r[0] == s)) for s in {r[0] for r in rows}))))
groups = defaultdict(list)
for st, p in rows:
    if p.startswith("notes/"):
        g = "notes"
    elif p.startswith("prompts/"):
        g = "prompts"
    elif p.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"):
        g = "pacer-merged-live"
    elif p.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        g = "phase16-port"
    elif p.startswith("reports/e2e-canopy-2026-09-02/drafts/"):
        b = p.rsplit("/", 1)[1]
        if b.startswith("lane12"):
            g = "drafts:lane12 (2026-10-10 briefs)"
        elif b.startswith("lane16P"):
            g = "drafts:lane16P briefs"
        else:
            g = "drafts:other " + b
    elif p.startswith("reports/e2e-canopy-2026-09-02/consensus/"):
        b = p.rsplit("/", 1)[1]
        g = "consensus:2026-10-10" if b.startswith("2026-10-10") else "consensus:phase16"
    elif p.startswith("util/ad-hoc/"):
        b = p.rsplit("/", 1)[1]
        if re.match(r"2026-10-10_phase12_r\d", b):
            g = "util:2026-10-10 lane probes"
        elif re.match(r"2026-10-10_phase12_ledger_round\d+_corrections", b):
            g = "util:2026-10-10 passes"
        elif b.startswith("2026-10-10_"):
            g = "util:2026-10-10 other"
        elif re.match(r"2026-10-2[45]_phase16_r\d_", b):
            g = "util:phase16 round probes"
        elif re.match(r"2026-10-25_phase16_ledger_round\d_corrections", b):
            g = "util:phase16 round passes"
        else:
            g = "util:other " + b + " [" + st + "]"
    else:
        g = "other " + p
    groups[g].append((st, p))

for g in sorted(groups):
    items = groups[g]
    sts = "".join(sorted({s for s, _ in items}))
    print(f"{len(items):4} [{sts}] {g}")
    if g in ("prompts", "notes") or g.startswith("drafts:other") or g.startswith("util:2026-10-10 other"):
        for s, p in items:
            print(f"        {s} {p}")

probes = groups.get("util:phase16 round probes", [])
by_round = defaultdict(int)
for _, p in probes:
    by_round[re.search(r"_phase16_(r\d)_", p).group(1)] += 1
print("phase16 round probes by round:", dict(sorted(by_round.items())))
