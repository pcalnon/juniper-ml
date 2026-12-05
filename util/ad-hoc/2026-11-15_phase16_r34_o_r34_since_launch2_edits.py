# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_since_launch2_edits.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 31 (orchestrator): move the common brief's "Since the freeze" source from the first probe (09:10Z) to the
re-probe right before the launch (09:23Z): the facts' and sweeps' file names to their ``launch2`` runs, and the 09:13:44Z
question's answer (09:18:12Z), found by the re-run sweep. Writes the open PRs' line, ``orch/r34_open_prs.txt``, from the
re-probe's figures (44 PRs, juniper-ml#2521 the one opened since the first probe). Each edit must match once. Usage,
from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_since_launch2_edits.py
"""

import sys
from pathlib import Path

SINCE = Path("tmp/phase16-round34/orch/r34_common_since.md")
PRS = Path("tmp/phase16-round34/orch/r34_open_prs.txt")
EDITS = [
    ("`tmp/phase16-round34/orch/pass_facts/r34_count_2360_launch.txt`", "`tmp/phase16-round34/orch/pass_facts/r34_count_2360_launch2.txt`"),
    ("(`tmp/phase16-round34/orch/r34_facts_launch_stdout.txt`, `pass_facts/reflogs_{head,origin}_launch.txt`)", "(`tmp/phase16-round34/orch/r34_facts_launch2_stdout.txt`, `pass_facts/reflogs_{head,origin}_launch2.txt`)"),
    ("`tmp/phase16-round34/orch/r34_ask_sweep_launch.txt`), lists", "`tmp/phase16-round34/orch/r34_ask_sweep_launch2.txt`, run at 09:23Z), lists"),
    ("that arc's worktrees), unanswered when read;", "that arc's worktrees), answered at 09:18:12Z;"),
    ("(`r34_ask_sweep_all_1107_launch.txt`)", "(`r34_ask_sweep_all_1107_launch2.txt`)"),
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
    "`tmp/phase16-round34/orch/pass_facts/r34_open_pr_paths_bypr_launch.txt` and `…_launch2.txt`). 38 of them share a "
    "path with #2360, the same eight paths: `ci.yml`, `AGENTS.md`, `CHANGELOG.md`, `docs/REFERENCE.md`, "
    "`docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, `scripts/wake_the_claude.bash`, `tests/test_predict_merge.py` and "
    "`tests/test_wake_the_claude.py` (`tmp/phase16-round34/orch/pass_facts/r34_2360_shared_launch2.txt`). No PR has "
    "been opened from `docs/canopy-e2e-phase16`, which has no remote branch, and none for Phase 17.\n",
    encoding="utf-8",
)
print("edited", SINCE, "and wrote", PRS)
