# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_pre_grep_rev.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pre-launch pass (orchestrator, session 71f42d9f): ``git grep -n -F`` each fixed string given in a
revision's whole tree (``tmp/`` is not tracked), printing file, line and the line cut to 230 characters, so that every
tracked cite of a scratch file can be found in one read. Reads only; writes nothing. Usage, from the worktree root:
    python3 -B tmp/phase16-round36/o/r36_pre_grep_rev.py <rev> <needle> [<needle> ...]
"""

import subprocess  # nosec B404 - runs git with fixed argv
import sys

rev, needles = sys.argv[1], sys.argv[2:]
argv = ["git", "grep", "-n", "-F"]
for n in needles:
    argv += ["-e", n]
argv += [rev, "--"]
out = subprocess.run(argv, capture_output=True, text=True, check=False).stdout  # nosec B603 B607 - fixed argv
rows = out.splitlines()
for row in rows:
    _, path, line, text = row.split(":", 3)
    print(f"{path}:{line}: {text.strip()[:230]}")
print(f"{len(rows)} lines")
