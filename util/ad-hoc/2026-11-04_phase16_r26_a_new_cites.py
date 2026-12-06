# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'new_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: list every line-number citation (`:N` or `:N-M`) in the lines round 25 added to the eight pass files
and the two new handoffs, with the words before it, so that each can be checked against its target.

Usage: python3 new_cites.py <diff> <path> ...
"""

import re
import sys
from pathlib import Path

CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
diff, wanted = Path(sys.argv[1]), set(sys.argv[2:])
cur = None
for ln in diff.read_text(encoding="utf-8").split("\n"):
    if ln.startswith("+++ "):
        cur = ln[6:] if ln.startswith("+++ b/") else None
        continue
    if cur in wanted and ln.startswith("+") and not ln.startswith("+++"):
        for m in CITE.finditer(ln):
            s = max(0, m.start() - 70)
            print(f"{Path(cur).name[:40]}: …{ln[s:m.end() + 15]}…")
