#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8B (adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_branch_paths_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8B probe p04: categorise `git diff --name-status f694a450 33d3605e` (written to branch_namestatus.txt)
and count each class that h1025's "Changed by this session" and the PR body draft's Files list name.
Prints counts and any path no class claims."""
import re
import sys
from pathlib import Path

D = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round8/lane16PR8B"
rows = [ln.split("\t") for ln in (D / "branch_namestatus.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
classes = {}


def put(cls, st, p):
    classes.setdefault(cls, []).append((st, p))


R = "reports/e2e-canopy-2026-09-02/"
for st, p in rows:
    if p.startswith("notes/"):
        put("notes", st, p)
    elif p.startswith("prompts/"):
        put("prompts", st, p)
    elif p.startswith(R + "pacer-merged-live/"):
        put("reports/pacer-merged-live", st, p)
    elif p.startswith(R + "phase16-port/"):
        put("reports/phase16-port", st, p)
    elif p.startswith(R + "drafts/"):
        name = p[len(R + "drafts/"):]
        if name.startswith("lane16P"):
            put("drafts/lane16P briefs", st, p)
        elif name.startswith("lane12"):
            put("drafts/lane12 briefs (2026-10-10)", st, p)
        elif "pr_body_draft" in name:
            put("drafts/PR body drafts", st, p)
        else:
            put("drafts/other", st, p)
    elif p.startswith(R + "consensus/"):
        name = p[len(R + "consensus/"):]
        if "phase16_port" in name:
            put("consensus/phase16", st, p)
        elif "phase12_round" in name:
            put("consensus/2026-10-10 rounds", st, p)
        else:
            put("consensus/other", st, p)
    elif p.startswith("util/ad-hoc/"):
        name = p[len("util/ad-hoc/"):]
        if st == "M":
            put("util/repairs (M)", st, p)
        elif re.match(r"2026-10-10_phase12_ledger_round\d+_corrections\.py$", name):
            put("util/2026-10-10 passes", st, p)
        elif re.match(r"2026-10-10_phase12_r\d", name):
            put("util/2026-10-10 lane probes", st, p)
        elif re.match(r"2026-10-2\d_phase16_ledger_round\d+_corrections\.py$", name):
            put("util/phase16 round passes", st, p)
        elif re.match(r"2026-10-2\d_phase16_r\d+_", name):
            put("util/phase16 archived probes", st, p)
        elif name.startswith("2026-10-26_phase16_orchestrator_"):
            put("util/phase16 gate helpers", st, p)
        elif name in ("2026-10-23_phase16_canopy_line_relocator.py", "2026-10-24_phase16_home_path_literal_rewrite.py",
                      "2026-10-24_archive_phase16_lane_probes.py", "2026-10-24_phase16_probes_codeql_fixes.py"):
            put("util/phase16 tools (relocator, G5, archiver, fixer)", st, p)
        elif name.startswith("2026-10-10_"):
            put("util/2026-10-10 other (instruments, wrappers, review tools)", st, p)
        else:
            put("util/UNCLASSIFIED", st, p)
    else:
        put("UNCLASSIFIED", st, p)

total = 0
for cls in sorted(classes):
    n = len(classes[cls])
    total += n
    print(f"{n:4d}  {cls}")
print(f"{total:4d}  TOTAL")
for cls in ("prompts", "notes", "drafts/other", "drafts/PR body drafts", "consensus/other", "util/UNCLASSIFIED", "UNCLASSIFIED",
            "util/2026-10-10 other (instruments, wrappers, review tools)", "reports/phase16-port", "util/repairs (M)",
            "util/phase16 round passes", "util/phase16 gate helpers", "consensus/phase16"):
    if cls in classes:
        print(f"== {cls}")
        for st, p in classes[cls]:
            print(f"   {st} {p}")
# per-round archived probe counts
per = {}
for st, p in classes.get("util/phase16 archived probes", []):
    m = re.match(r"util/ad-hoc/2026-10-2\d_phase16_r(\d+)_([ab])_", p)
    key = f"r{int(m.group(1))}{m.group(2)}" if m else f"unmatched:{p}"
    per[key] = per.get(key, 0) + 1
print("phase16 archived probes per round/lane:", sorted(per.items()))
sys.exit(0)
