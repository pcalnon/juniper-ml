# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 33's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run unless
--real is given. Round 32's ``r32_archive_lanes.py`` with its round, labels and excludes moved to round 33, written
whole by the session that runs round 33 (the copy had kept round 32's ``--round 32``, labels and excludes; its copied
form is ``tmp/phase16-round33/orch/pre_hand/r33_archive_lanes.py.txt``); the date is the first argument. Each lane's
excludes are its report's Housekeeping list: directories (globbed) and single copies (the archiver takes *.py only, so
only .py copies are named). Lane A's: its directories of replays, extractions, copies, controls and reconstructions,
its five forks' among them, and its single copies (``pass_r32.py``, its sessions fork's ``arch_*`` and its shape
fork's ``arch_*``, ``pass_*``, ``*_36ef`` and ``*_0b25`` copies); any other copy is left to the archiver's own copy
recognition. Lane B's: its extraction directories, its forks' among them, and its quick-G5 fork's copy of the G5 tool.
Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_archive_lanes.py <YYYY-MM-DD> [--real]
"""

import subprocess  # nosec B404 - runs a repository script
import sys

DATE = sys.argv[1]
LANES = [
    "a=lane16PR33A=Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners)",
    "b=lane16PR33B=Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records)",
]
A_DIRS = ["replay", "replay_check", "orig_1067", "frozen", "frozen_h", "buildroot", "moveroot", "testroot", "testroot_mut",
          "testroot_ref36f4", "testroot_mut_ref36f4", "fillroot", "arch", "triage", "f_windows/t1067", "f_windows/t36ef",
          "f_windows/tools", "f_facts/t36", "f_facts/t1067", "f_sessions/rd_arch", "f_probes/ext", "f_probes/arch36",
          "f_probes/t36", "f_probes/sc", "f_shape/at36ef", "f_shape/at1067", "f_shape/adhoc", "__pycache__",
          "f_windows/__pycache__", "f_facts/__pycache__", "f_sessions/__pycache__", "f_probes/__pycache__",
          "f_shape/__pycache__"]
A_COPIES = ["pass_r32.py", "f_sessions/arch_r31_tools_run.py", "f_sessions/arch_r32_rd_tools_run_fixed.py",
            "f_sessions/arch_r32_tools_run.py", "f_shape/arch_hand_breaks.py", "f_shape/arch_r31_g5_classify.py",
            "f_shape/arch_r31_win_check.py", "f_shape/arch_table_cells.py", "f_shape/pass_r31_36ef.py",
            "f_shape/pass_r32_copy.py", "f_shape/push_groups_36ef.py", "f_shape/safe_merge_36ef.py",
            "f_shape/test_tmp_0b25.py", "f_shape/tmp_check_0b25.py"]
B_DIRS = ["x36", "x10", "m4bae", "f_banners/h36", "f_banners/h10", "f_cites/x36", "f_cites/x10", "f_cites/h36",
          "f_cites/h10", "f_cites/tools", "__pycache__", "f_qg5/__pycache__", "f_banners/__pycache__", "f_cites/__pycache__"]
B_COPIES = ["f_qg5/g5tool.py"]
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round33", "--round", "33", "--date", DATE]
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
