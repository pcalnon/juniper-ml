# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_grep_final.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pass (drafting fork of session 74ae8526): list where the tracked tree at a commit names the twelve outputs
of round 34's pre-launch pass's final read that round 34's pass's final read overwrote (Lane 16P-R35B's MINOR 2 and
NIT 2; Lane 16P-R35A's NIT 2): the two ask sweeps, the facts tool's stdout and its nine outputs under ``pass_facts/``.
Runs ``git grep -n -F`` once per name at the commit and prints ``<path>:<line>: <name>`` per hit, with no line text.
Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_grep_final.py <commit>
"""

import subprocess  # nosec B404 - runs git grep with fixed argv
import sys

NAMES = [
    "r34_ask_sweep_final.txt",
    "r34_ask_sweep_all_1107_final.txt",
    "r34_ask_sweep{,_all_1107}_final.txt",
    "r34_facts_final_stdout.txt",
    "reflogs_head_final.txt",
    "reflogs_origin_final.txt",
    "r34_main_overlap_final.txt",
    "r34_count_2360_final.txt",
    "r34_open_pr_paths_bypr_final.txt",
    "r34_open_pr_paths_final.txt",
    "r34_open_pr_stdout_final.txt",
    "r34_2360_shared_stdout_final.txt",
    "r34_listeners_final.txt",
    "pass_facts/*_final.txt",
]
commit = sys.argv[1]
for name in NAMES:
    r = subprocess.run(["git", "grep", "-n", "-F", "-e", name, commit, "--"], capture_output=True, text=True, check=False)  # nosec B603 B607 - fixed argv
    hits = [ln.split(":", 3) for ln in r.stdout.splitlines()]
    print(f"{name}: {len(hits)}")
    for h in hits:
        print(f"  {h[1]}:{h[2]}")
