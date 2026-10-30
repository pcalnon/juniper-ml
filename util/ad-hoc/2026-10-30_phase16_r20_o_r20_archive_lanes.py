# Archived 2026-10-30: Phase 16 review, round 20, The orchestrator of round 20 (its assembly of the round-20 common brief, its runs of the report and lane archives with their excludes, the prescreen and one hook on a path list, its re-derivation of #2360's conflicts with main, the branch's overlap with main and the primaries' reflogs, and its building of the round-20 pass from a span-safe spec) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r20_archive_lanes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run round 20's lane-probe archive through the orchestrator's wrapper, with each lane's excludes; a dry run
unless --real is given. Run from the juniper-ml worktree root."""

import subprocess  # nosec B404 - runs a repository script
import sys

LANES = [
    "a=lane16PR20A=Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo)",
    "b=lane16PR20B=Lane 16P-R20B (adversarial on round 19's changes, and on what the trio's stop and main's move make of the artifact: the f039 relaunch's bar, revert with apply, the census's screenshots and TMPDIR, the reads of #2360's request and the re-arm, option 3's precondition, the G5 account, the banners and the citations by section)",
]
A_DIRS = [
    "adhoc_7b30", "adhoc_bc31", "all_bc31", "arch", "base7b30", "bybl", "frozen", "gen", "gtmp", "handoffs_bc31",
    "__pycache__", "replay", "srcs", "tars", "tmpl", "triage", "wrapin", "wrapout", "wraptools",
]
A_COPIES = ["pass_r19_frozen.py"]
B_EXCL = ["ctl/*", "freeze/*", "parent/*"]

cmd = [sys.executable, "util/ad-hoc/2026-10-26_phase16_orchestrator_probe_archive_wrapper.py", "--scratch", "tmp/phase16-round20", "--round", "20", "--date", "2026-10-30"]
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
