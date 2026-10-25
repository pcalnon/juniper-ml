#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p01_categorize_changed.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2B probe 01: categorise the branch's changed paths (git diff --name-status f694a450 486e05ba)
against the categories the 2026-10-25 handoff's "Changed by this session" names.

Input: names_f694_486.txt (name-status) in this directory. Prints counts per category and every path that
falls in no category the handoff names.
"""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = []
for line in (HERE / "names_f694_486.txt").read_text().splitlines():
    status, path = line.split("\t", 1)
    rows.append((status, path))

cats = defaultdict(list)


def cat(path):
    if path == "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md":
        return "ledger"
    if path.startswith("prompts/thread-handoff_automated-prompts/"):
        return "handoff:" + path.rsplit("/", 1)[1]
    if path.startswith("reports/e2e-canopy-2026-09-02/pacer-merged-live/"):
        return "pacer-merged-live"
    if path.startswith("reports/e2e-canopy-2026-09-02/phase16-port/"):
        return "phase16-port"
    if path.startswith("reports/e2e-canopy-2026-09-02/drafts/"):
        name = path.rsplit("/", 1)[1]
        if name.startswith("lane16P"):
            return "drafts:lane16P"
        if name == "phase12_pr_body_draft.md":
            return "drafts:pr_body"
        return "drafts:2026-10-10 briefs"
    if path.startswith("reports/e2e-canopy-2026-09-02/consensus/"):
        return "consensus:" + path.rsplit("/", 1)[1]
    if path.startswith("util/ad-hoc/"):
        name = path.rsplit("/", 1)[1]
        if re.match(r"2026-10-10_phase12_r[0-9]", name):
            return "util:2026-10-10 lane probes"
        if re.match(r"2026-10-10_phase12_ledger_round\d+_corrections\.py$", name):
            return "util:2026-10-10 passes"
        if name.startswith("2026-10-24_phase16_r1_"):
            return "util:phase16 r1 probes"
        if name.startswith("2026-10-10_"):
            return "util:2026-10-10 other (instruments, wrappers, review tools)"
        if name in ("2026-10-04_f058_census_v2_live.py", "2026-10-04_f058_census_v2_shim.py",
                    "2026-10-05_f058_census_v2_release_trace.py", "2026-10-05_f058_watchdog_alias_replay.py"):
            return "util:repaired census instruments"
        if name in ("2026-10-23_phase16_canopy_line_relocator.py", "2026-10-24_phase16_home_path_literal_rewrite.py",
                    "2026-10-24_archive_phase16_lane_probes.py", "2026-10-24_phase16_probes_codeql_fixes.py"):
            return "util:phase16 new tools"
        if re.match(r"2026-10-2\d_phase16_ledger_round\d+_corrections\.py$", name):
            return "util:phase16 passes"
        return "util:OTHER " + name
    return "OTHER"


for status, path in rows:
    cats[cat(path)].append((status, path))

for key in sorted(cats):
    sts = Counter(s for s, _ in cats[key])
    print(f"{len(cats[key]):4d}  {key}  {dict(sts)}")

print()
print("Paths in 'util:2026-10-10 other' category:")
for status, path in cats.get("util:2026-10-10 other (instruments, wrappers, review tools)", []):
    print("   ", status, path)
print()
print("Paths in OTHER / util:OTHER categories:")
for key in cats:
    if key.startswith("OTHER") or key.startswith("util:OTHER"):
        for status, path in cats[key]:
            print("   ", status, path)
print("total", len(rows))
sys.exit(0)
