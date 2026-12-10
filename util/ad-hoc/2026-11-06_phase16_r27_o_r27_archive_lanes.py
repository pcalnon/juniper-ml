# Archived 2026-11-06: Phase 16 review, round 27, The orchestrator of round 27 (its round-27 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 27's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-27 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r27_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 27's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Round 26's ``r26_archive_lanes.py`` with its round, lanes and excludes moved to round 27.
Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR27A=Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners)",
    "b=lane16PR27B=Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing)",
]
# Each lane's excludes, from its report's Housekeeping: directories (globbed) and single copies.
A_DIRS = ["ex", "replay", "frozen_bec1", "x1956", "xc356", "xda8a", "arch", "r26paths", "sc", "triage", "cnt", "build",
          "tbuild", "tbuild_raise", "tbuild_grow2", "gh", "__pycache__"]
A_COPIES = []
B_DIRS = ["ext_bec", "ext_1956", "cnt", "arch_r26", "replay", "replay_bec", "gate", "triage", "__pycache__"]
B_COPIES = []
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round27", "--round", "27", "--date", "2026-11-04"]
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
