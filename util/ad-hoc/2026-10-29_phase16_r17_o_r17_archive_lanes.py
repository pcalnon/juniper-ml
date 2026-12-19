# Archived 2026-10-29: Phase 16 review, round 17, The orchestrator of round 17 (its assembly of the round-17 common brief and pass template, its run of the lane archive with its excludes, its count of the primaries' reflog entries, and its diagnosis of a pass window's wrap) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r17_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 17's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR17A=Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring)",
    "b=lane16PR17B=Lane 16P-R17B (adversarial on round 16's changes: #2360's figures from the baseline it writes, the re-arm's commands, the f008 prohibition, the owner's menu with O13, the kill rule's pid stops, and the primaries pulled under the trio)",
]
A_DIRS = ["arch16", "arch_all", "base", "frozen", "gen", "gen_inputs", "gtmp_root", "listings", "prefix16", "probecheck", "replay", "replay2", "tmpl"]
A_COPIES = [
    "archive_wrapper.py", "archiver.py", "build_template_r16.py", "check_doc_links_a2c5.py", "e2e_finding_triage.py",
    "excluded_by_content.py", "fixer_a2c5.py", "g5_check_a2c5.py", "g5_tool_a2c5.py", "gen_r15.py",
    "gtmp_check_96c54b9f.py", "p1wave_c5350c98.py", "pass_r16.py", "precommit_files.py", "prescreen.py",
    "show_r15.py", "unrecognised_by_blob.py", "word_diff_r15.py",
]
B_EXCL = ["a2c5/*", "x_c535/*", "cb11/*", "checker_96c5.py"]

cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round17", "--round", "17", "--date", "2026-10-29"]
for lane in LANES:
    cmd += ["--lane", lane]
for d in A_DIRS:
    cmd += ["--exclude", f"a={d}/*"]
for f in A_COPIES:
    cmd += ["--exclude", f"a={f}"]
for x in B_EXCL:
    cmd += ["--exclude", f"b={x}"]
if "--real" in sys.argv[1:]:
    cmd.append("--real")
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
