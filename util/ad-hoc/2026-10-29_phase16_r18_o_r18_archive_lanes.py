# Archived 2026-10-29: Phase 16 review, round 18, The orchestrator of round 18 (its assembly of the round-18 common brief and pass template, and its run of the lane archive with its excludes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r18_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 18's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR18A=Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit)",
    "b=lane16PR18B=Lane 16P-R18B (adversarial on round 17's changes: the f008 and apply bars, the drivers' screenshots, the owner's five-option menu, the re-arm's read-back, the primaries pulled under the trio, and the kill rule's stops)",
]
A_DIRS = [
    "adhoc8471", "adhoca2c5", "arch17", "bcb_root", "ci", "fixer_replay", "frozen", "g5_pre", "gen_inputs", "gen_tree",
    "gtmp_mine", "__pycache__", "replay", "tmpl_orch", "x_c535",
]
A_COPIES = [
    "archiver_8471.py", "bcb_archived.py", "build_template_r17_archived.py", "check_doc_links_8471.py", "checker_96c5.py",
    "e2e_finding_triage.py", "excluded_by_content.py", "fixer_8471.py", "g5_check_8471.py", "g5_tool_8471.py",
    "gen_out_pass_r17.py", "gen_r15.py", "pass_r17_frozen.py", "r11_a_p13.py", "r16_b_p01_archived.py", "r9_b_p04.py",
    "show_r15.py", "unrecognised_by_blob.py", "word_diff_r15.py",
]
B_EXCL = ["c535/*", "rebuild_brief/*", "x/*"]

cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round18", "--round", "18", "--date", "2026-10-29"]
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
