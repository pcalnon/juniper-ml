# Archived 2026-11-07: Phase 16 review, round 29, The orchestrator of round 29 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 29's findings, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its short-line check, its building of the round-29 pass, and its hand archives of round 28's one-off and of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r29_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 29's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Round 28's ``r28_archive_lanes.py`` with its round, labels and excludes moved to round 29 (its
round argument had stayed "28" in the copy, which this one names as "29"). Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR29A=Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners)",
    "b=lane16PR29B=Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing)",
]
# Each lane's excludes, from its report's Housekeeping: directories (globbed) and single copies (the archiver takes
# *.py only, so only .py copies are named).
A_DIRS = ["replay", "ref2c43", "c5e1", "bec1", "build", "build_nocomma", "fillroot", "arch", "arch61", "arch_o",
          "adhoc_2c43", "adhoc_c5e1", "handoffs_2c43", "triage", "sc", "onefix", "testroot", "testroot_mut", "pyc61",
          "__pycache__"]
A_COPIES = ["pass_r28.py", "show.py", "prescreen.py", "r25_sweep_body.py"]
B_DIRS = ["at2c43", "atc5e1", "briefs", "replay", "m3", "__pycache__"]
B_COPIES = []
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round29", "--round", "29", "--date", "2026-11-06"]
for lane in LANES:
    cmd += ["--lane", lane]
for lane, dirs, copies in (("a", A_DIRS, A_COPIES), ("b", B_DIRS, B_COPIES)):
    for d in dirs:
        cmd += ["--exclude", f"{lane}={d}/*"]
    for f in copies:
        cmd += ["--exclude", f"{lane}={f}"]
if "--real" in sys.argv[1:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
