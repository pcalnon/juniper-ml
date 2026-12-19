# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_archive_reports.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Archive round 36's two lane reports, verbatim, through the round archiver. Rewritten whole for round 36 by session
5c37c94e-9a2c-4de6-aa9e-ac88b413998a, which archives round 36 (the form it replaced, round 35's copied with its paths
and names moved, is ``tmp/phase16-round36/orch/pre_hand/r36_archive_reports.py.copied.txt``): its session, title,
introduction, agents, labels, marker and output name. The lanes ran in session 6d72d0f4-739d-4198-b0d7-772e1688305f,
which started in the worktree tidy-hugging-wozniak, entered this one by EnterWorktree and launched them here; its
transcript, with its subagents directory, now stands under the juniper-ml primary's project directory (relocated at
that session's exit), not under this worktree's slug, where its launch record placed it. Neither lane was resumed: in
each lane's transcript the only plain-string user record is its prompt, line 1 (``r36_prompt_records.py``), so each
lane's last assistant text is its report. Lane 16P-R36A's report opens with a line written before its VERDICT line; the
archiver takes the whole text and keys on no VERDICT. Run with ``--round 1`` and a marker no record holds, as round
35's lanes were archived: the archiver then reads each transcript whole, takes its last text, and labels it "not
resumed". The output's date is the archive's, given as the first argument. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_archive_reports.py <YYYY-MM-DD>
"""

import subprocess  # nosec B404 - runs a repository script
import sys
from pathlib import Path

DATE = sys.argv[1]
SESSION = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/6d72d0f4-739d-4198-b0d7-772e1688305f"
TITLE = "Phase 16 (the port) ledger validation, round 36 — validator reports (verbatim)"
INTRO = (
    "Two lanes reviewed the frozen local commit b35c3e5e (juniper-ml worktree distributed-giggling-clarke, branch "
    "docs/canopy-e2e-phase16), round 36's pre-launch pass, on round 35's f89a60a2, and with it round 35's pass, which "
    "no lane had reviewed: the 8 substitutions in 4 files of "
    "util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py, which the pre-launch session's fork "
    "(agent a87a01113712dc2a7) drafted, built and gated, with no lane's report behind it, by the owner's standing "
    "instruction of 2026-11-15 00:11:51Z (\"Every round\"): the probe-archive record's paragraph for round 35's check "
    "fork's eleven probes, archived by hand (the round-36 handoff's known slip); round 35's record's account of their "
    "one CodeQL fix and of both moves of the ledger's sizes in its gates paragraph (8 bytes, then 165); h1025's landing "
    "figures on the pass's tree (5,923 REST calls in 75 groups, 2,736 paths, the ledger 1,735,483 bytes); the pass in "
    "h1025's Git state and Changed list and in the PR body draft's Files; and its record; and round 35's pass, the 48 "
    "substitutions in 6 files of util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py, its 100 lane probes, "
    "the orchestrator's 116 scripts, two gate scripts and its check fork's eleven probes, and its two new banners. "
    "Round 36 was launched on b35c3e5e on 2026-11-15 at 22:55:18Z by session 6d72d0f4-739d-4198-b0d7-772e1688305f, "
    "from the goal statement of prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-15_canopy-phase16-round35-frozen-round36-next.md, "
    "both lanes on claude-opus-5-5 (the owner's ruling of 2026-11-15 00:11:51Z, \"Opus now, 2 at a time\"), with "
    "juniper-ml main at edea2eb1 (juniper-ml#2591, 13:33:42Z); each prompt pointed to its lane brief and the common "
    "brief by path and sha256 rather than carrying the brief verbatim (tmp/phase16-round36/orch/r36_launch_record.md; "
    "the briefs' sha256 in orch/r36_briefs_sha256_b35c.txt). Neither lane was resumed, so each report below is its "
    "transcript's last assistant text: in each transcript the only plain-string user record is its prompt, line 1. "
    "Lane 16P-R36B reported at 23:30:37Z and Lane 16P-R36A at 23:56:55Z; Lane 16P-R36A's report opens with a line "
    "written before its VERDICT line, archived as written. Archived by session 5c37c94e-9a2c-4de6-aa9e-ac88b413998a "
    "from ~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/6d72d0f4-739d-4198-b0d7-772e1688305f/subagents/, "
    "where session 6d72d0f4's transcript stands since its exit. Briefs: "
    "reports/e2e-canopy-2026-09-02/drafts/lane16PR36_common_brief.md and lane16PR36{A,B}_phase16_port_brief.md."
)
AGENTS = [
    "a90a12a0655a55864=Lane 16P-R36A — replay and re-derivation, on the freeze b35c3e5e, of the two passes no lane has "
    "reviewed: round 36's pre-launch pass (replay, builder check, values, four gate runs, the slip's and the clause's "
    "evidence, record, figures), then round 35's pass (replay, the tools fork's move, the drafting and check forks and "
    "the edits after them, values, five gate runs and the size prediction, build and windows, records, lane o's "
    "archive, banners, figures)",
    "a4ba67e50314046cc=Lane 16P-R36B — adversarial on round 36's pre-launch pass, which no lane has read, and on round "
    "35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, "
    "the landing's figures, the record's account of itself and the lines it moved; then h1025's landing resume, the "
    "precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, "
    "and its record",
]
cmd = [
    sys.executable,
    "util/ad-hoc/2026-09-23_archive_consensus_reports_by_round.py",
    "--round", "1",
    "--session-dir", str(SESSION),
    "--marker", "PHASE16-PORT-ROUND36-NO-SPLIT-MARKER",
    "--title", TITLE,
    "--intro", INTRO,
    "--out", f"reports/e2e-canopy-2026-09-02/consensus/{DATE}_validator_reports_phase16_port_round36.md",
    *AGENTS,
]
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
