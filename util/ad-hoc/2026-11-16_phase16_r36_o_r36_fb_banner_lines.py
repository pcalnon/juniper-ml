# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fb_banner_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork: for each round handoff given, print the line range of its SUPERSEDED banner (the block of
``> `` lines from line 3) at a commit, the banner's width, and its first 100 characters, so that the briefs cite the
banners by the freeze's own lines. Reads ``git show`` only. Usage, from the worktree root:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_banner_lines.py <commit> <name> [<name> ...]
"""

import subprocess  # nosec B404 - runs git show with fixed argv
import sys

D = "prompts/thread-handoff_automated-prompts/"
commit = sys.argv[1]
for name in sys.argv[2:]:
    r = subprocess.run(["git", "show", f"{commit}:{D}{name}"], capture_output=True, text=True, check=False)  # nosec B603 B607
    if r.returncode:
        print(f"{name}: not at {commit}")
        continue
    lines = r.stdout.split("\n")
    q = [i + 1 for i, ln in enumerate(lines) if ln.startswith(">")]
    if not q:
        print(f"{name}: no banner; {len(lines)} lines")
        continue
    first, last = q[0], q[0]
    while last < len(lines) and lines[last].startswith(">"):
        last += 1
    widest = max(len(lines[i - 1]) for i in range(first, last + 1))
    print(f"{name}: banner :{first}-{last} ({last - first + 1} lines, widest {widest}); file {len(lines)} lines; {lines[first - 1][:100]}")
