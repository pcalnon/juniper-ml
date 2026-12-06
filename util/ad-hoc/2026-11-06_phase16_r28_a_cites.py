# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: list every line-number citation (a backticked `:N` or `:N-M`, or "line N") in round 27's added lines
of the given files, with the words before it, so that each can be checked against what it names.
Usage: python3 cites.py <diff file> <path> [<path> ...]
"""

import re
import sys
from pathlib import Path

CITE = re.compile(r"`[^`\s]*:(\d+)(?:-(\d+))?`|\blines? (\d+)")


def added(diff):
    out, cur, newno = {}, None, 0
    for line in Path(diff).read_text(encoding="utf-8").split("\n"):
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            continue
        if line.startswith("@@ "):
            newno = int(re.match(r"@@ -\S+ \+(\d+)", line).group(1))
            continue
        if cur and line.startswith("+") and not line.startswith("+++"):
            out.setdefault(cur, []).append((newno, line[1:]))
            newno += 1
    return out


add = added(sys.argv[1])
for path in sys.argv[2:]:
    rows = add.get(path, [])
    text = " ".join(t.strip() for _n, t in rows)
    seen = 0
    for m in CITE.finditer(text):
        a = max(0, m.start() - 110)
        print(f"{Path(path).name}: …{text[a:m.end() + 25]}…")
        seen += 1
    print(f"== {Path(path).name}: {seen} citations in {len(rows)} added lines")
