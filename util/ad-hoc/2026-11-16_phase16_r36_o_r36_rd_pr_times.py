# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_rd_pr_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's drafting fork: for each juniper-ml PR number given, print its state, createdAt, closedAt and mergedAt by
one read-only ``gh pr view`` (no title, no body, no author). Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_rd/rd_pr_times.py <n> [<n> ...]
"""

import subprocess  # nosec B404 - runs gh with fixed argv
import sys

for n in sys.argv[1:]:
    r = subprocess.run(["gh", "pr", "view", n, "--repo", "pcalnon/juniper-ml", "--json", "state,createdAt,closedAt,mergedAt",
                        "--jq", '"\\(.state) created=\\(.createdAt) closed=\\(.closedAt) merged=\\(.mergedAt)"'],
                       capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"#{n} {(r.stdout or r.stderr).strip()}")
