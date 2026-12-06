# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p04_path_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Overlap between the branch's changed paths and other path lists, plus the cited files' exposure.

Usage: python3 -I p04_path_overlap.py <branch name-status file> <label>=<path list> [...]
Each path list is one path per line (a `gh api .../compare` or a PR's files list, first TSV column or bare).
Also reports whether each list touches a file Phase 16 cites by line (CITED below), which shares no path with the
branch but can move the cited lines.
Lane 16P-R10B, round 10 of Phase 16's review.
"""

import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


CITED = [
    "util/reap_pytest_orphans.bash",
    "util/isolated_stack.bash",
    "util/ad-hoc/2026-09-04_canopy_verify_instance.bash",
    ".pre-commit-config.yaml",
    "juniper-doc-tools/juniper_doc_tools/check_doc_links.py",
    ".claude/skills/service-smoke/SKILL.md",
    ".claude/skills/ui-test-author/SKILL.md",
    "util/ad-hoc/2026-08-10_ea_finish_cells.bash",
    "util/ad-hoc/2026-09-23_a_n2_stack.bash",
    "util/ad-hoc/e2e_f037_ab_premerge_leg.bash",
    "util/ad-hoc/e2e_canopy_leg_restart.bash",
    "util/ad-hoc/2026-09-08_cascor_leg_swap.bash",
    "util/ad-hoc/e2e_f039_relaunch_canopy.bash",
    "util/kill_all_pythons.bash",
    "util/juniper_worker_kill.bash",
    "util/soak_run_probe.py",
    "util/ad-hoc/restart_leg_preserving_env.py",
    "notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md",
    "util/worktree_cleanup.bash",
    "util/ad-hoc/2026-09-24_push_phase9_signed_groups.py",
    "util/wait_for_checks.py",
    "util/safe_merge.py",
]


def read_list(path):
    out = []
    for line in _p16_lines(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line:
            continue
        parts = line.split("\t")
        out.append(parts[1] if len(parts) >= 2 and parts[0] in {"A", "M", "D", "added", "modified", "removed", "renamed"} else parts[0])
    return out


def main():
    branch = {}
    for line in _p16_lines(sys.argv[1], encoding="utf-8"):
        st, path = line.rstrip("\n").split("\t", 1)
        branch[path] = st
    print(f"branch: {len(branch)} paths ({sum(1 for s in branch.values() if s == 'A')} added, {sum(1 for s in branch.values() if s == 'M')} modified)")
    for arg in sys.argv[2:]:
        label, path = arg.split("=", 1)
        paths = read_list(path)
        shared = sorted(set(paths) & set(branch))
        cited = sorted(set(paths) & set(CITED))
        print(f"\n== {label}: {len(paths)} paths; shared with the branch: {len(shared)}")
        for p in shared:
            print(f"   shared: {p} (branch {branch[p]})")
        print(f"   touches cited files: {len(cited)}")
        for p in cited:
            print(f"   cited: {p}")


if __name__ == "__main__":
    main()
