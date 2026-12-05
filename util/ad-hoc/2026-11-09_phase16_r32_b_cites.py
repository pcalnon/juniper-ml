#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: list every backticked line cite (`:N` or `:N-M`) in a text span, with 90 characters before it and
whether a revision (`at `<sha>``, `there`, `as archived`, `as written`, `in the pre-fix copy`, ...) follows within
60 characters.

Usage: python3 cites.py <file> <from_line> <to_line>
"""
import re
import sys
from pathlib import Path

f, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
lines = Path(f).read_text(encoding="utf-8").splitlines()[lo - 1:hi]
text = " ".join(s.strip() for s in lines)
dated = re.compile(r"^[^.;]{0,60}?(at `[0-9a-f]{7,8}`|there|as archived|as written|pre-fix|as the lane|with its banner|at `36f40700`|at `63129d40`)")
for m in re.finditer(r"`:(\d+(?:-\d+)?)`", text):
    before = text[max(0, m.start() - 90):m.start()]
    after = text[m.end():m.end() + 70]
    d = bool(dated.match(after))
    print(f":{m.group(1):10s} dated={d!s:5s} ...{before[-90:]!r} | {after[:60]!r}")
