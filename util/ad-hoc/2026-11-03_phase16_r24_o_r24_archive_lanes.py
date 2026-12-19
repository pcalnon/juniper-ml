# Archived 2026-11-03: Phase 16 review, round 24, The orchestrator of round 24 (its round-24 common brief, its report and lane archives with their excludes, its re-derivation of round 24's findings, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-24 pass with its builder's attribution put back) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r24_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 24's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Round 23's ``r23_archive_lanes.py`` with its round, date, lanes and excludes moved to round 24.
Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR24A=Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners)",
    "b=lane16PR24B=Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing)",
]
# Each lane's excludes, from its report's Housekeeping: directories (globbed) and single copies.
A_DIRS = ["replay", "replay_check", "frozen_da8a", "build", "tbuild", "arch49", "adhoc_da8a", "adhoc_7be6",
          "handoffs_da8a", "added63", "g5before", "counts", "__pycache__"]
A_COPIES = [
    "pass_r21.py", "pass_r22.py", "pass_r23.py", "arch_*.py", "show.py", "r22_spec_build_copy.py", "g5_tool.py",
    "g5_check.py", "gtmp_check.py", "prescreen.py", "e2e_finding_triage.py", "adapter_25c5.py", "adapter_63fe.py",
    "cascor_*.py", "cc_client_741c.py",
]
B_DIRS = ["frozen", "e2e_da8a", "handoffs_da8a", "adhoc_da8a", "replay7", "__pycache__"]
B_COPIES = []
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round24", "--round", "24", "--date", "2026-11-03"]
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
