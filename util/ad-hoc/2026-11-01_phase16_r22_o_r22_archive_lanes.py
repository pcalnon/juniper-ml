# Archived 2026-11-01: Phase 16 review, round 22, The orchestrator of round 22 (its round-22 common brief, its report and lane archives with their excludes, its re-derivation of round 22's findings and of #2360's conflicts and the branch's overlap with main, its width gate and compile check, and its building of the round-22 pass with the builder's window-start check, block openers and stop label fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r22_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 22's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR22A=Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners)",
    "b=lane16PR22B=Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing)",
]
# Each lane's excludes, from its report's Housekeeping: directories (globbed) and single copies.
A_DIRS = ["replay", "frozen", "build", "all63", "arch43", "adhoc_1b79", "tree_5c27", "dz", "__pycache__"]
A_COPIES = [
    "pass_r21.py", "a_build_pass.py", "a_spec_build.py", "a_wrap_q.py", "a_gen_pass_r15.py", "a_show.py",
    "b20_spec_build.py", "fixer_5c27.py", "fixer_1b79.py", "prescreen.py", "archiver.py", "arch_a_p05.py",
]
B_DIRS = ["frozen", "prev", "diffs", "x1b79", "ctl"]
B_COPIES = []
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round22", "--round", "22", "--date", "2026-11-01"]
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
