# Archived 2026-11-08: Phase 16 review, round 30, The orchestrator of round 30 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 30's findings and of which round-29 tools ran, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on with the banner tool's fix, its citation sweep, its short-line check, its building of the round-30 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r30_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 30's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run unless
--real is given. Round 29's ``r29_archive_lanes.py`` with its round, date, labels and excludes moved to round 30 (the
copy had kept round 29's ``--round 29`` and date). Lane A's two forks wrote their probes in ``f6/`` and ``f7/``, which
the archiver names ``a_f6_…`` and ``a_f7_…``; their copy directories and single copies are excluded as the lane's
Housekeeping lists them. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round30/o/r30_archive_lanes.py <YYYY-MM-DD> [--real]
"""

import subprocess  # nosec B404 - runs a repository script
import sys

DATE = sys.argv[1]
LANES = [
    "a=lane16PR30A=Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners)",
    "b=lane16PR30B=Lane 16P-R30B (adversarial on round 29's changes: O13 and h1025's step 7 with v1.15.13 merged, canopy#788 and the pulls, item 37, the records as corrected, the one-off and the archive record, the banners and r29f, and the landing)",
]
# Each lane's excludes, from its report's Housekeeping: directories (globbed) and single copies (the archiver takes
# *.py only, so only .py copies are named).
A_DIRS = ["replay", "at6312", "base2c43", "buildroot", "testroot", "testroot_mut", "fillroot", "c5e1", "briefs27",
          "briefs29", "recon_cm", "f6/arch", "f6/diffs", "f6/fixer_test", "f6/fixer_test_o", "f7/post", "f7/x",
          "__pycache__"]
A_COPIES = ["pass_r28.py", "pass_r29.py", "r28_build_pass_archived.py", "r29_build_pass_archived.py",
            "r29_move_tools_archived.py", "block_words_archived.py", "show.py", "triage.py", "count_2360.py",
            "r29_a_reflogs_archived.py", "f6/prescreen.py", "f6/codeql_fixer.py"]
B_DIRS = ["ext", "x92", "xtri", "ref6312", "replay", "__pycache__"]
B_COPIES = []
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round30", "--round", "30", "--date", DATE]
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
