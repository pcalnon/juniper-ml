#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8B (adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_main_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8B probe p05: main's files since f694a450 (main_files.tsv, from a `gh api` GET of the compare API)
against the branch's 606 paths (branch_namestatus.txt), and against the tools and documents this branch cites.
Prints the shared paths, and main's paths among the cited tools/gates."""
import sys
from pathlib import Path

D = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round8/lane16PR8B"
main_rows = [ln.split("\t") for ln in (D / "main_files.tsv").read_text(encoding="utf-8").splitlines() if ln.strip()]
main_files = {r[1]: r[0] for r in main_rows}
branch = {ln.split("\t")[1] for ln in (D / "branch_namestatus.txt").read_text(encoding="utf-8").splitlines() if ln.strip()}
shared = sorted(set(main_files) & branch)
print(f"main files {len(main_files)}; branch paths {len(branch)}; shared {len(shared)}")
for p in shared:
    print("  SHARED", main_files[p], p)
WATCH = (
    "util/reap_pytest_orphans.bash", "util/isolated_stack.bash", "util/ad-hoc/2026-09-04_canopy_verify_instance.bash",
    "util/soak_run_probe.py", "util/kill_all_pythons.bash", "util/juniper_worker_kill.bash", "util/juniper_chop_all.bash",
    "util/experiments/", ".claude/skills/", "util/safe_merge.py", "util/wait_for_checks.py", "util/push_signed_commit.py",
    "util/home_path_literal_check.py", "util/ad-hoc/2026-10-05_codeql_python_prescreen.py", ".pre-commit-config.yaml",
    ".github/workflows/", ".gitignore", ".gitleaks.toml", "notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md",
    "AGENTS.md", "CLAUDE.md", "conf/", "util/ad-hoc/e2e_finding_triage.py", "util/ad-hoc/2026-09-24_push_phase9_signed_groups.py",
    "util/ad-hoc/2026-09-23_archive_consensus_reports_by_round.py", "notes/JUNIPER_2026-08-08_JUNIPER-CANOPY_E2E",
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY", "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-2", "reports/e2e-canopy", "util/systemd/", "tests/test_reap",
    "tests/test_isolated_stack", "util/worktree_cleanup.bash", "docs/REFERENCE.md",
)
print("main paths among the watched tools, gates and documents:")
for p in sorted(main_files):
    if any(p == w or p.startswith(w) for w in WATCH):
        print("  ", main_files[p], p)
sys.exit(0)
