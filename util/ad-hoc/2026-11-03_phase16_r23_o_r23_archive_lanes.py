# Archived 2026-11-03: Phase 16 review, round 23, The orchestrator of round 23 (its round-23 common brief, its report and lane archives with their excludes, its re-derivation of round 23's findings, of the open PRs' paths and of #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-23 pass with any > opening a block quote) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r23_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 23's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR23A=Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners)",
    "b=lane16PR23B=Lane 16P-R23B (adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing)",
]
# Each lane's excludes, from its report's Housekeeping: directories (globbed) and single copies.
A_DIRS = ["replay", "frozen7", "pristine1b79", "build", "trb", "p01_out", "p01_mut", "adhoc7", "p10_tree", "x68",
          "brief_arch", "brief_orig", "p13_pyc", "p21_dz", "__pycache__"]
A_COPIES = [
    "pass_r22.py", "arch_a_p05.py", "arch_b_p06.py", "arch_build_pass.py", "arch_gen_r15.py", "arch_o_brief.py",
    "arch_r21_spec_build.py", "arch_spec_build.py", "arch_test_builder.py", "arch_wrap_q.py", "r21_builder_body.py",
    "r22_builder_body.py", "scratch_o_brief.py", "show.py", "g5_tool.py", "g5_check.py", "gtmp_check.py",
    "m_script1.py", "m_script2.py",
]
B_DIRS = ["frozen", "dz23"]
B_COPIES = []
cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round23", "--round", "23", "--date", "2026-11-01"]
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
