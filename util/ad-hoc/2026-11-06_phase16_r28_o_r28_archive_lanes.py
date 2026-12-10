# Archived 2026-11-06: Phase 16 review, round 28, The orchestrator of round 28 (its round-28 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 28's findings, of other sessions' transcripts, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-28 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r28_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 28's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Round 27's ``r27_archive_lanes.py`` with its round, date, lanes and excludes moved to round 28.
Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR28A=Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners)",
    "b=lane16PR28B=Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing)",
]
# Each lane's excludes, from its report's Housekeeping: directories (globbed) and single copies.
A_DIRS = ["replay", "bec1tree", "bec1", "c5e1", "x1956", "build27", "testroot", "testroot_mut", "arch61", "adhoc_c5e1",
          "handoffs", "rep4", "r26o", "g5rev", "preg5", "ban", "sc", "triage", "pyc61", "__pycache__"]
A_COPIES = ["arch_*.py", "pass_r25.py", "pass_r26.py", "pass_r27.py", "archiver.py", "g5tool.py", "prescreen.py",
            "triage.py", "show.py", "p1wave.py", "r26b_p01.py", "r26b_p01b.py"]
B_DIRS = ["c5e1", "bec1", "ext_c5e1", "replay", "tools", "r26o_frozen", "r27o_frozen", "__pycache__"]
B_COPIES = ["pass27_copy.py"]
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round28", "--round", "28", "--date", "2026-11-06"]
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
