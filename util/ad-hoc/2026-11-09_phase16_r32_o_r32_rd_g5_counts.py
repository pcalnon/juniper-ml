# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_g5_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): count the files that ``git grep -l 'gate G5'`` lists at given revisions, within
``util/ad-hoc`` and repository-wide (``tmp/`` excluded by the pathspec, the counting ruling's explicit choice), and the
files on disk (tracked and untracked, under ``util/ad-hoc``) that carry the G5 tool's marker on line 1 or 2 or a hand
marker, so that Lane 16P-R32A's NIT 4 (143, 145, 147) and the G5 account (107 = 100 by the tool + 7 by hand) are
re-derived at source. Writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_g5_counts.py <rev> [<rev> ...]
"""

import subprocess  # nosec B404 - runs git grep with fixed argv
import sys
from pathlib import Path

TOOL = "rewritten by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py"


def grep_l(rev, *pathspec):
    r = subprocess.run(["git", "grep", "-l", "gate G5", rev, "--", *pathspec], capture_output=True, text=True, check=False)  # nosec B603 B607 - fixed argv
    return [ln for ln in r.stdout.splitlines() if ln]


def main():
    for rev in sys.argv[1:]:
        ad = grep_l(rev, "util/ad-hoc")
        whole = grep_l(rev, ".", ":(exclude)tmp")
        print(f"{rev}: git grep -l 'gate G5': util/ad-hoc {len(ad)}, repo-wide (tmp/ excluded) {len(whole)}")
    tool = hand = 0
    for p in sorted(Path("util/ad-hoc").glob("*.py")):
        head = p.read_text(encoding="utf-8", errors="replace").splitlines()[:6]
        if any("gate G5" in ln and "home_path_literal_rewrite" in ln for ln in head[:2]):
            tool += 1
        elif any("gate G5" in ln and "by hand" in ln for ln in head[1:6]):
            hand += 1
    print(f"on disk, util/ad-hoc/*.py: tool marker on line 1 or 2: {tool}; hand marker on lines 2-6: {hand}")


if __name__ == "__main__":
    main()
