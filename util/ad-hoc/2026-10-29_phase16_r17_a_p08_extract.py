# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_extract.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 08: extract files from a commit's git objects into a scratch root, by `git show <rev>:<path>`.

Reads git objects only (never the working tree). Paths are matched against `git ls-tree` output saved beforehand.

Usage (from the worktree root): python3 p08_extract.py <rev> <ls-tree names file> <regex> <out root>
Writes <out root>/<path> for every listed path the regex matches, and prints how many it wrote.
"""

import re
import subprocess  # nosec B404 - runs git show with a fixed argv
import sys
from pathlib import Path

rev, listing, pattern, out = sys.argv[1], Path(sys.argv[2]), re.compile(sys.argv[3]), Path(sys.argv[4])
n = 0
for line in listing.read_text(encoding="utf-8").splitlines():
    path = line.split(" ", 1)[1] if " " in line and re.match(r"^[0-9a-f]{40} ", line) else line
    if not pattern.search(path):
        continue
    data = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, check=True).stdout  # nosec B603 B607
    target = out / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    n += 1
print(f"wrote {n} files under {out}")
