# Archived 2026-10-29: Phase 16 review, round 19, The orchestrator of round 19 (its assembly of the round-19 common brief and pass template, its span-safe wrapping of the pass's hand-written texts, and its runs of the report and lane archives with their excludes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r19_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 19's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR19A=Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits)",
    "b=lane16PR19B=Lane 16P-R19B (adversarial on round 18's changes: the f039 relaunch's bar, the apply bar's reach, the canopy log's readers, f008 in a step list, the email-free reads of #2360's request, the menu, the G5 totals and the PR body draft's exception)",
]
A_DIRS = [
    "adhoc7b30", "bcb_root", "ci", "frozen", "gen", "gen_tree", "gtmp_root", "h17", "new_docs", "__pycache__", "replay",
    "tmpl", "x_c535",
]
A_COPIES = [
    "builder_r17_frozen.py", "check_doc_links_7b30.py", "g5_tool.py", "h17_pre_edit_copy.py", "pass_r17.py", "pass_r18.py",
    "r18_a_p13.py",
]
B_EXCL = ["c535/*", "r18new/*", "x/*"]

cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round19", "--round", "19", "--date", "2026-10-29"]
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
