# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 36's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run unless
--real is given. Rewritten whole for round 36 by session 5c37c94e-9a2c-4de6-aa9e-ac88b413998a, which archives round 36:
the form it replaced, round 35's copied with its paths and names moved by ``r36_copy_tools.py``, still carried round
35's ``--round 35``, labels and excludes (its copied form is
``tmp/phase16-round36/orch/pre_hand/r36_archive_lanes.py.copied.txt``). The lanes are Lane 16P-R36A and Lane 16P-R36B
of session 6d72d0f4. The date is the first argument. Each lane's excludes are its report's Housekeeping list ("Leave out
of any archive") and its forks' returns' lists (``f1/return.md`` and ``f2/return.md`` for lane A,
``forkF1/forkF1_return.md`` and ``forkF2/forkF2_return.md`` for lane B): directories (globbed) and single copies (the
archiver takes *.py only, so only .py copies are named; the lanes' other files are not archived anyway). Lane A's: its
seventeen extraction, copy and control directories in ``p1/`` and ``p2/`` (``p1/fig/`` holds ``g5root/``, a deliberate
G5 control whose file carries a home-path literal, which must never be archived) and its copy ``p2/block_words.py``;
its fork F1's ``x/`` and ``copies/``; its fork F2's eight directories. Lane B's: its six directories and its six
extracted scripts; its fork F1's ``tools/`` and ``subs/`` and its extraction ``pass_r34.py``; its fork F2's ``x_hand/``,
its three ``r34_*_copy.py`` and its extraction ``cascor_settings_f97e.py``. Any other copy is left to the archiver's own
copy recognition by blob. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_archive_lanes.py <YYYY-MM-DD> [--real]
"""

import subprocess  # nosec B404 - runs a repository script
import sys

DATE = sys.argv[1]
LANES = [
    "a=lane16PR36A=Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures)",
    "b=lane16PR36B=Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record)",
]
A_DIRS = ["p1/replay", "p1/f89", "p1/b35", "p1/ext", "p1/btest", "p1/fullbuild", "p1/fc_archived", "p1/fig",
          "p2/replay35", "p2/f89six", "p2/build35", "p2/sizepred", "p2/o_archived", "p2/bash_archived", "p2/ab_archived",
          "p2/tree_r35_242", "p2/pyc227", "f1/x", "f1/copies", "f2/mv", "f2/bt", "f2/arch", "f2/x", "f2/y", "f2/tools",
          "f2/tx", "f2/drafts"]
A_COPIES = ["p2/block_words.py"]
B_DIRS = ["x_b35c", "x_f89a", "x_9645", "x_fc_f89a", "replay_r36pre", "gtmp_check", "forkF1/tools", "forkF1/subs",
          "forkF2/x_hand"]
B_COPIES = ["codeql_fixer.py", "push_groups_b35c.py", "push_groups_main.py", "push_signed_b35c.py", "push_signed_main.py",
            "open_signed_pr_b35c.py", "forkF1/pass_r34.py", "forkF2/r34_*_copy.py", "forkF2/cascor_settings_f97e.py"]
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round36", "--round", "36", "--date", DATE]
for lane in LANES:
    cmd += ["--lane", lane]
for lane, dirs, copies in (("a", A_DIRS, A_COPIES), ("b", B_DIRS, B_COPIES)):
    for d in dirs:
        cmd += ["--exclude", f"{lane}={d}/*"]
    for f in copies:
        cmd += ["--exclude", f"{lane}={f}"]
if "--real" in sys.argv[2:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
