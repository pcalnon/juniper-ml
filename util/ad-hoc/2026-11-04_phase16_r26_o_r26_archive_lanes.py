# Archived 2026-11-04: Phase 16 review, round 26, The orchestrator of round 26 (its round-26 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 26's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-26 pass, and its hand archive of the gate scripts) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r26_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 26's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Round 25's ``r25_archive_lanes.py`` with its round, date, lanes and excludes moved to round 26.
Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR26A=Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners)",
    "b=lane16PR26B=Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing)",
]
# Each lane's excludes, from its report's Housekeeping: directories (globbed) and single copies.
A_DIRS = ["replay", "frozen_1956", "build", "tbuild", "git_da8a", "git_7be6", "x1956", "xc356", "mut", "triage",
          "g5tool", "pyc", "__pycache__"]
A_COPIES = ["pass_r25.py", "arch_*.py", "show.py", "prescreen.py", "block_words.py"]
B_DIRS = ["x", "replay", "frozen1956", "cnt", "src_cascor", "src_canopy", "__pycache__"]
B_COPIES = ["replay_pass_r25.py", "triage_copy.py"]
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round26", "--round", "26", "--date", "2026-11-04"]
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
