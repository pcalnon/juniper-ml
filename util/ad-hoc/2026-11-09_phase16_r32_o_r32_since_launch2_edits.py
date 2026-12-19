# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_since_launch2_edits.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 31 (orchestrator): move the common brief's "Since the freeze" source from the first probe (09:10Z) to the
re-probe right before the launch (09:23Z): the facts' and sweeps' file names to their ``launch2`` runs, and the 09:13:44Z
question's answer (09:18:12Z), found by the re-run sweep. Writes the open PRs' line, ``orch/r32_open_prs.txt``, from the
re-probe's figures (44 PRs, juniper-ml#2521 the one opened since the first probe). Each edit must match once. Usage,
from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_since_launch2_edits.py
"""

import sys
from pathlib import Path

SINCE = Path("tmp/phase16-round32/orch/r32_common_since.md")
PRS = Path("tmp/phase16-round32/orch/r32_open_prs.txt")
EDITS = [
    ("`tmp/phase16-round32/orch/pass_facts/r32_count_2360_launch.txt`", "`tmp/phase16-round32/orch/pass_facts/r32_count_2360_launch2.txt`"),
    ("(`tmp/phase16-round32/orch/r32_facts_launch_stdout.txt`, `pass_facts/reflogs_{head,origin}_launch.txt`)", "(`tmp/phase16-round32/orch/r32_facts_launch2_stdout.txt`, `pass_facts/reflogs_{head,origin}_launch2.txt`)"),
    ("`tmp/phase16-round32/orch/r32_ask_sweep_launch.txt`), lists", "`tmp/phase16-round32/orch/r32_ask_sweep_launch2.txt`, run at 09:23Z), lists"),
    ("that arc's worktrees), unanswered when read;", "that arc's worktrees), answered at 09:18:12Z;"),
    ("(`r32_ask_sweep_all_1107_launch.txt`)", "(`r32_ask_sweep_all_1107_launch2.txt`)"),
]
text = SINCE.read_text(encoding="utf-8")
for old, new in EDITS:
    if text.count(old) != 1:
        sys.exit(f"edit does not match once: {old[:60]!r} ({text.count(old)})")
    text = text.replace(old, new)
SINCE.write_text(text, encoding="utf-8")
PRS.write_text(
    "44 at 09:23Z (272 paths counted by PR, 107 distinct), none of them the branch's, against 94 at round 30's final "
    "re-read (2026-11-08 01:42:04Z; 420 paths counted by PR, 113 distinct); one of them, juniper-ml#2521 (the yamaguchi "
    "remount's records, 23 paths), opened between 09:10Z and 09:23Z (`diff` of "
    "`tmp/phase16-round32/orch/pass_facts/r32_open_pr_paths_bypr_launch.txt` and `…_launch2.txt`). 38 of them share a "
    "path with #2360, the same eight paths: `ci.yml`, `AGENTS.md`, `CHANGELOG.md`, `docs/REFERENCE.md`, "
    "`docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, `scripts/wake_the_claude.bash`, `tests/test_predict_merge.py` and "
    "`tests/test_wake_the_claude.py` (`tmp/phase16-round32/orch/pass_facts/r32_2360_shared_launch2.txt`). No PR has "
    "been opened from `docs/canopy-e2e-phase16`, which has no remote branch, and none for Phase 17.\n",
    encoding="utf-8",
)
print("edited", SINCE, "and wrote", PRS)
