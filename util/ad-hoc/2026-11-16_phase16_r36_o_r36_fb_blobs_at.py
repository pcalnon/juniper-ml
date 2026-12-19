# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fb_blobs_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork: print the blob id of each given path at each given commit (``git rev-parse``), one row per
path, so that the briefs can say which of the scripts the landing and step 2 name moved on ``main`` or in the
juniper-ml primary after the freeze. Reads only. Usage, from the worktree root:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_blobs_at.py <commit,commit,...> <path> [<path> ...]
"""

import subprocess  # nosec B404 - runs git rev-parse with fixed argv
import sys

commits = sys.argv[1].split(",")
print("path " + " ".join(commits))
for path in sys.argv[2:]:
    row = []
    for c in commits:
        r = subprocess.run(["git", "rev-parse", "--short=8", f"{c}:{path}"], capture_output=True, text=True, check=False)  # nosec B603 B607
        row.append(r.stdout.strip() or "-")
    same = "same" if len(set(row)) == 1 else "MOVED"
    print(f"{path}: {' '.join(row)}  {same}")
