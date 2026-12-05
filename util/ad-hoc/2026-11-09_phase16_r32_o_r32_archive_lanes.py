# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 32's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run unless
--real is given. Round 31's ``r31_archive_lanes.py`` with its round, labels and excludes moved to round 32 by hand (the
copy had kept round 31's ``--round 31``, labels and excludes; its copied form is
``tmp/phase16-round32/orch/pre_hand/r32_archive_lanes.py.txt``); the date is the first argument. Each lane's excludes
are its report's Housekeeping list: directories (globbed) and single copies (the archiver takes *.py only, so only .py
copies are named). Lane A's: its directories of extractions, copies, controls and reconstructions, its forks' among
them, and its single copies (``pass_r31.py``, ``g5c_1067.py``, its facts fork's ``arch_*``, and its shape fork's
``arch_*``, ``*_copy``, ``*_1067*`` and ``*_0b25*``); its shape fork's ``pass_r30.py``, which its Housekeeping does not
name, is left to the archiver's own copy recognition. Lane B's: its four directories; its other copies are not .py.
Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_archive_lanes.py <YYYY-MM-DD> [--real]
"""

import subprocess  # nosec B404 - runs a repository script
import sys

DATE = sys.argv[1]
LANES = [
    "a=lane16PR32A=Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners)",
    "b=lane16PR32B=Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing)",
]
A_DIRS = ["replay", "frozen", "buildroot", "moveroot", "testroot", "testroot_mut", "fillroot", "rd", "arch", "builders",
          "t6312", "t2c43", "triage", "f_facts/t36", "f_probes/ext", "f_probes/pyc", "f_probes/sc", "f_shape/new",
          "f_shape/at36f4", "f_shape/at6312", "f_shape/hall", "f_windows/t36", "f_windows/t1067", "f_windows/t6312",
          "f_windows/tools", "__pycache__", "f_facts/__pycache__", "f_probes/__pycache__", "f_shape/__pycache__",
          "f_windows/__pycache__"]
A_COPIES = ["pass_r31.py", "g5c_1067.py", "f_facts/arch_pull_actor.py", "f_facts/arch_window_activity.py",
            "f_shape/arch_g5_classify.py", "f_shape/arch_hand_breaks.py", "f_shape/arch_rebuild92.py",
            "f_shape/arch_short_lines.py", "f_shape/arch_table_cells.py", "f_shape/arch_win_check.py",
            "f_shape/builder_copy.py", "f_shape/safe_merge_1067.py", "f_shape/test_tmp_0b25.py",
            "f_shape/tmp_check_0b25.py"]
B_DIRS = ["ext", "hx", "hx36", "hx63", "__pycache__"]
B_COPIES = []
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round32", "--round", "32", "--date", DATE]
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
