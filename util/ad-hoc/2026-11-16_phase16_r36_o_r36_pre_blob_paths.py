# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_pre_blob_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pre-launch pass (orchestrator, session 71f42d9f): for each blob id prefix given, name the paths that hold
it in the first commit given, then print each such path's blob id in every other commit given, so that "it holds
X by blob id at every commit it has stood on" can be checked for a commit the primary moved to after the freeze.
Reads only (``git ls-tree -r``, ``git rev-parse``); writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_pre_blob_paths.py <base-commit> <blob,blob,...> <commit> [<commit> ...]
"""

import subprocess  # nosec B404 - runs git with fixed argv
import sys


def git(*argv):
    return subprocess.run(["git", *argv], capture_output=True, text=True, check=False).stdout  # nosec B603 B607


base, blobs, others = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
paths = {}
for line in git("ls-tree", "-r", base).splitlines():
    meta, path = line.split("\t", 1)
    sha = meta.split()[2]
    for b in blobs:
        if sha.startswith(b):
            paths.setdefault(b, []).append(path)
for b in blobs:
    for path in paths.get(b, ["(no path holds it at the base)"]):
        row = [f"{b} {path}:"]
        for c in others:
            row.append(f"{c}={git('rev-parse', '--short=8', f'{c}:{path}').strip() or '-'}")
        print("  ".join(row))
