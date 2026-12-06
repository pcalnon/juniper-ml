# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 35's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run unless
--real is given. Rewritten whole for round 35 by session 74ae8526-3506-4ead-9389-6e34103dc790, which archives round 35:
the form it replaced still carried round 34's ``--round 34``, labels and excludes (its copied form is
``tmp/phase16-round35/orch/pre_hand/r35_archive_lanes.py.copied.txt``). The lanes are Lane 16P-R35A and Lane 16P-R35B
of session 71f42d9f. The date is the first argument. Each lane's excludes are its report's Housekeeping list ("Leave out
of any archive") and its forks' returns' lists (``forkF1/return.md`` and ``forkF2/return.md`` for lane A,
``fork1/return.md`` to ``fork3/return.md`` for lane B): directories (globbed) and single copies (the archiver takes *.py
only, so only .py copies are named, and the lanes' other files, tars, listings and outputs, are not archived anyway).
Lane A's: its own twenty extraction, copy and control directories; its fork F1's directories, its seven files extracted
at commits (``pass_r3*``, ``gen_r15_57ab``, ``move_tools_archived_57ab``, ``builder_r3{3,4}_archived``) and its tool
copies in ``tools/``; its fork F2's three trees, ``x/`` and ``tools34/``, and its eight copies of others' tools in its
own directory. Lane B's: its extractions (``src/``, ``tree_9645/``, ``at_9645/``, ``arch_*.py``,
``gtmp_checker_main.py``), its replay and tool copies; F1's five trees, ``r35o_tree/`` and its three ``*_main.py``
extractions; F2's ``hand/``, its two tool copies and its three files at commits; F3's ``subs/``, ``tools/`` and
``pass_r34_copy.py``. Any other copy is left to the archiver's own copy recognition by blob. Run from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round35/o/r35_archive_lanes.py <YYYY-MM-DD> [--real]
"""

import subprocess  # nosec B404 - runs a repository script
import sys

DATE = sys.argv[1]
LANES = [
    "a=lane16PR35A=Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures)",
    "b=lane16PR35B=Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next)",
]
A_DIRS = ["ext", "replay1", "root_p", "root_s", "controls", "tools_copy", "arch57", "tree9645", "tree57", "gtmp_copy",
          "gtmp34", "root_g5", "g5tree57", "full_57ab_then_9645", "fixroot", "fixroot_o", "g5root", "sc_copies",
          "banners", "pyc", "forkF1/replay9", "forkF1/at57ab", "forkF1/root10*", "forkF1/ctl_*", "forkF1/root_mv*",
          "forkF1/root_tb*", "forkF1/rd_archived", "forkF1/fc_archived", "forkF1/tools", "forkF2/t1e5a", "forkF2/t57ab",
          "forkF2/t9645", "forkF2/x", "forkF2/tools34"]
A_COPIES = ["forkF1/pass_r34_57ab.py", "forkF1/pass_r33_4963.py", "forkF1/pass_r34pre_57ab.py", "forkF1/gen_r15_57ab.py",
            "forkF1/move_tools_archived_57ab.py", "forkF1/builder_r33_archived.py", "forkF1/builder_r34_archived.py",
            "forkF2/show.py", "forkF2/r34_block_words.py", "forkF2/record_types.py", "forkF2/prompt_records.py",
            "forkF2/tool_calls.py", "forkF2/reflog_read.py", "forkF2/ask_headers.py", "forkF2/sweep_headers.py"]
B_DIRS = ["src", "tree_9645", "at_9645", "replay", "tools", "fork1/tree_*", "fork1/r35o_tree", "fork1/__pycache__",
          "fork2/hand", "fork3/subs", "fork3/tools"]
B_COPIES = ["arch_*.py", "gtmp_checker_main.py", "fork1/*_main.py", "fork2/r34_ask_options.py",
            "fork2/r34_phrase_records.py", "fork2/g5_tool_9645.py", "fork2/o_r34_build_common_brief_57ab.py",
            "fork2/r33_a_reflogs_57ab.py", "fork3/pass_r34_copy.py"]
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round35", "--round", "35", "--date", DATE]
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
