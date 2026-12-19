# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_added_citations.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 17: every line-number citation (``:N`` or ``:N-M`` in backticks, or ``file:N``) in the lines
round 20 added, that was not already in the file's removed lines, with its file, line and left context.

Usage: python3 p17_added_citations.py <u0 diff>
"""

import re
import sys
from collections import Counter
from pathlib import Path

CITE = re.compile(r"([A-Za-z0-9_./-]*):(\d+)(?:-(\d+))?")
cur = None
plus, minus = {}, {}
for line in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
    if line.startswith("+++ b/"):
        cur = line[6:]
        plus.setdefault(cur, [])
        minus.setdefault(cur, Counter())
    elif line.startswith("--- "):
        continue
    elif line.startswith("-") and cur:
        for m in CITE.finditer(line[1:]):
            minus[cur][m.group(0)] += 1
    elif line.startswith("+") and cur:
        plus[cur].append(line[1:])
for path, lines in plus.items():
    seen = Counter(minus[path])
    for t in lines:
        for m in CITE.finditer(t):
            g = m.group(0)
            if re.fullmatch(r"\d{1,2}:\d{2}", g) or re.match(r"^\d{2}:\d{2}", t[m.start():m.start() + 5]):
                continue  # a time of day
            if seen[g] > 0:
                seen[g] -= 1
                continue
            left = t[max(0, m.start() - 70):m.start()]
            print(f"{Path(path).name[:30]}: {g!r:40s} <- {left!r}")
