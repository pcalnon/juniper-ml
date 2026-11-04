# Archived 2026-11-04: Phase 16 review, round 26, The orchestrator of round 26 (its round-26 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 26's findings, of the owner's answers in other sessions, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-26 pass, and its hand archive of the gate scripts) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r26_main_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the paths main changed since the branch's base with the branch's own (its commits plus what is staged), and
count main's commits since that base, as h1025's landing step asks before the push. Run from the juniper-ml worktree
root: python3 tmp/phase16-round26/o/r26_main_overlap.py [base, default f694a450] [main ref, default origin/main]
"""

import subprocess
import sys


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


base = sys.argv[1] if len(sys.argv) > 1 else "f694a450"
main = sys.argv[2] if len(sys.argv) > 2 else "origin/main"
mine = set(git("diff", "--name-only", base, "HEAD").split()) | set(git("diff", "--name-only", "--cached", "HEAD").split())
theirs = set(git("diff", "--name-only", base, main).split())
commits = git("rev-list", "--count", f"{base}..{main}").strip()
print(f"branch paths (committed + staged): {len(mine)}; main's paths since {base}: {len(theirs)} in {commits} commits")
shared = sorted(mine & theirs)
print(f"shared: {len(shared)}")
for p in shared:
    print("  ", p)
