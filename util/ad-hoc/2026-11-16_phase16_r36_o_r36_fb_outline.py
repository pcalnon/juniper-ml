# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_fb_outline.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's brief fork (session 71f42d9f's fork): print an outline of a file at a commit, by ``git show``: every
heading, every numbered item's or top-level bullet's first line, and every sub-bullet that opens with bold text, with
its line number at that commit, cut to a width, so that the briefs cite the freeze's own line numbers. With
``--grep``, print instead every line holding one of the given substrings. Reads only. Usage, from the worktree root:
    python3 -B tmp/phase16-round35/orch/fork_briefs/fb_outline.py <commit> <path> [<from> <to>] [--grep s1,s2] [--width N]
"""

import re
import subprocess  # nosec B404 - runs git show with fixed argv
import sys

args = sys.argv[1:]
grep = None
width = 140
if "--grep" in args:
    i = args.index("--grep")
    grep = [s for s in args[i + 1].split(",") if s]
    del args[i : i + 2]
if "--width" in args:
    i = args.index("--width")
    width = int(args[i + 1])
    del args[i : i + 2]
commit, path = args[0], args[1]
lo = int(args[2]) if len(args) > 2 else 1
hi = int(args[3]) if len(args) > 3 else 10**9
text = subprocess.run(["git", "show", f"{commit}:{path}"], capture_output=True, text=True, check=True).stdout  # nosec B603 B607
pat = re.compile(r"^(#+ |\d+\. |- |  - \*\*|   - \*\*|    - \*\*|\*\*)")
for n, line in enumerate(text.split("\n"), 1):
    if n < lo or n > hi:
        continue
    if grep is not None:
        if any(s in line for s in grep):
            print(f"{n}: {line[:width]}")
    elif pat.match(line):
        print(f"{n}: {line[:width]}")
