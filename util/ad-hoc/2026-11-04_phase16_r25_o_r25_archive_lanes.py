# Archived 2026-11-04: Phase 16 review, round 25, The orchestrator of round 25 (its round-25 common brief, its report and lane archives with their excludes, its re-derivation of round 25's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-25 pass) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r25_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 25's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Round 24's ``r24_archive_lanes.py`` with its round, date, lanes and excludes moved to round 25.
Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR25A=Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners)",
    "b=lane16PR25B=Lane 16P-R25B (adversarial on round 24's changes: the demo copies' records, a restarted leg's copy and the restart recipe, item 35, the bar on the trio's ports, O13, the banners, #2360's new head, the records and the landing)",
]
# Each lane's excludes, from its report's Housekeeping: directories (globbed) and single copies.
A_DIRS = ["replay", "frozen_da8a", "frozen_c356", "build", "tbuild", "arch50", "unfixed31", "g5root", "src_cascor",
          "src_canopy", "mut", "pyc", "__pycache__"]
A_COPIES = [
    "pass_r24.py", "arch_*.py", "show.py", "archiver.py", "prescreen.py", "e2e_finding_triage.py",
    "excluded_by_content.py", "unrecognised_by_blob.py", "g5_gtmp_on_files.py", "g5_check.py",
]
B_DIRS = ["replay8", "frozen_c356", "scripts_c356", "src", "__pycache__"]
B_COPIES = ["pass_r24.py", "e2e_finding_triage.py"]
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round25", "--round", "25", "--date", "2026-11-04"]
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
