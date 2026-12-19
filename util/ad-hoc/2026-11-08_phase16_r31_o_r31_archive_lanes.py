# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 31's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run unless
--real is given. Round 30's ``r30_archive_lanes.py`` with its round, labels and excludes moved to round 31 (the copy
had kept round 30's ``--round 30``, labels and excludes); the date is the first argument. Each lane's excludes are
its report's Housekeeping list: directories (globbed) and single copies (the archiver takes *.py only, so only .py
copies are named). Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round31/o/r31_archive_lanes.py <YYYY-MM-DD> [--real]
"""

import subprocess  # nosec B404 - runs a repository script
import sys

DATE = sys.argv[1]
LANES = [
    "a=lane16PR31A=Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners)",
    "b=lane16PR31B=Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing)",
]
# Each lane's excludes, from its report's Housekeeping. Lane A's: its directories of extractions, copies, controls and
# reconstructions (its forks' among them), its builders' copies but its own ``code_cmp.py``, its fork's ``remake/``
# copies but ``repl_cmp.py``, and its single copies. Lane B's: its three directories; its other copies are not .py.
A_DIRS = ["replay", "frozen", "buildroot", "moveroot", "testroot", "testroot_mut", "fillroot", "triage",
          "f_facts/counts", "f_facts/arch", "f_probes/ext", "f_probes/pyc", "f_probes/sc", "__pycache__"]
A_COPIES = ["pass_r30.py", "pass_r29.py", "arch_build_pass.py", "arch_fill_facts.py", "arch_gen.py",
            "arch_move_tools.py", "arch_spec_build.py", "arch_test_builder.py", "arch_wrap_q.py", "fill_body.py",
            "block_words.py", "show.py", "para_sweep.py", "short_lines.py", "g5_rewrite_tool.py",
            "r29_win_check_archived.py", "r29_a_reflogs_archived.py", "rebuild92_archived.py"]
A_COPIES += [f"builders/r{n}.py" for n in (22, 24, 25, 26, 27, 28, 29, 30)]
A_COPIES += ["f_probes/remake/r30_spec_build.py", "f_probes/remake/r30_wrap_q.py"]
B_DIRS = ["count", "x36", "tools", "__pycache__"]
B_COPIES = []
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round31", "--round", "31", "--date", DATE]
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
