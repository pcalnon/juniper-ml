#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11B (adversarial on round 10's changes: the removals under the retention ruling, the TMPDIR bound, the leg restart's command, the reaper check, O13 and the G-TMP step) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p01_path_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11B probe p01: does main (since f694a450) share a path with this branch?

Reads two plain-text listings written by earlier commands (no git in this file):
  gh_main_files.txt    -- gh api compare f694a450...main, .files[].filename
  branch_name_status.txt -- git diff --name-status f694a450 6a098df8
Prints the counts, the added/modified split, the shared paths, and every path of
main's that this branch's documents cite by name (from a list of cited files).
"""
import sys
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
main_files = [ln.strip() for ln in (SCR / "gh_main_files.txt").read_text().splitlines() if ln.strip()]
status = [ln.split("\t") for ln in (SCR / "branch_name_status.txt").read_text().splitlines() if ln.strip()]
branch = {p[-1]: p[0] for p in status}
print("main files:", len(main_files))
print("branch paths:", len(branch), "A:", sum(1 for v in branch.values() if v == "A"), "M:", sum(1 for v in branch.values() if v == "M"), "other:", sorted({v for v in branch.values() if v not in ("A", "M")}))
shared = sorted(set(main_files) & set(branch))
print("shared:", len(shared))
for s in shared:
    print("  SHARED", branch[s], s)
print("branch modified paths:")
for p, v in sorted(branch.items()):
    if v != "A":
        print("  ", v, p)
# cited files of interest
cited = [
    "util/reap_pytest_orphans.bash", "util/isolated_stack.bash", "util/ad-hoc/2026-09-04_canopy_verify_instance.bash",
    ".pre-commit-config.yaml", "util/kill_all_pythons.bash", "util/juniper_worker_kill.bash",
    "util/ad-hoc/2026-08-10_ea_finish_cells.bash", "util/ad-hoc/2026-09-23_a_n2_stack.bash",
    "util/ad-hoc/e2e_f037_ab_premerge_leg.bash", "util/ad-hoc/e2e_canopy_leg_restart.bash",
    "util/ad-hoc/2026-09-08_cascor_leg_swap.bash", "util/ad-hoc/e2e_f039_relaunch_canopy.bash",
    "util/ad-hoc/restart_leg_preserving_env.py", "notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md",
    "juniper-doc-tools/juniper_doc_tools/check_doc_links.py", "util/home_path_literal_check.py",
    "conf/home_path_literal_baseline.json", "util/ad-hoc/2026-09-24_push_phase9_signed_groups.py",
    "util/wait_for_checks.py", "util/safe_merge.py", "util/ad-hoc/2026-10-05_codeql_python_prescreen.py",
    "util/ad-hoc/e2e_finding_triage.py", "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md",
    ".claude/skills/service-smoke/SKILL.md", ".claude/skills/ui-test-author/SKILL.md", "util/soak_run_probe.py",
    "util/ad-hoc/2026-10-20_phase15_rebuild_shared_files_for_landing.py",
    "util/ad-hoc/2026-09-23_archive_consensus_reports_by_round.py",
]
print("cited files changed on main:")
for c in cited:
    if c in main_files:
        print("  MAIN-CHANGED", c)
sys.exit(0)
