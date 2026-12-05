# Archived 2026-11-01: Phase 16 review, round 21, The orchestrator of round 21 (its assembly of the round-21 common brief, its runs of the report and lane archives with their excludes, its re-derivation of round 21's findings at source, of #2360's conflicts with main, the branch's overlap with main and the stopping session's notice, its diff controls, its width gate, and its building of the round-21 pass from a span-safe spec with the builder's q wrap, # test and window ends fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r21_main_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the paths main changed since the branch's base with the branch's own (its commits plus what is staged), and
count main's commits since that base, as h1025's landing step asks before the push. Run from the juniper-ml worktree
root: python3 tmp/phase16-round20/o/r20_main_overlap.py [base, default f694a450] [main ref, default origin/main]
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
