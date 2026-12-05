# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rd_merged_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork of round 31's pass (re-derivation): print each PR's mergedAt and merge commit with its committer time, by gh
GETs, so a merge time given in the ledger can be checked against GitHub's mergedAt. Writes nothing.
    python3 -B tmp/phase16-round31/orch/fork_rd/merged_at.py <repo>#<n> [...]
"""

import subprocess  # nosec B404 - runs gh with fixed argv
import sys

for arg in sys.argv[1:]:
    repo, num = arg.split("#")
    r = subprocess.run(["gh", "pr", "view", num, "--repo", f"pcalnon/{repo}", "--json", "mergedAt,mergeCommit", "--jq", '"\\(.mergedAt) \\(.mergeCommit.oid[0:8])"'], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    merged, sha = r.stdout.split()
    c = subprocess.run(["gh", "api", f"repos/pcalnon/{repo}/commits/{sha}", "--jq", ".commit.committer.date"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{repo}#{num}: mergedAt {merged} commit {sha} committed {c.stdout.strip()}")
