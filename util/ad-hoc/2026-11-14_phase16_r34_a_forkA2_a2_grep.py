#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA2/a2_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A2: print each match of a regex in a file with its line number and some context (the host's grep is ugrep,
which refused a bounded-context pattern as too complex).

usage: a2_grep.py <file> <regex> [context chars, default 90] [first-last line range]
"""
import re
import sys
from pathlib import Path

path, rx = sys.argv[1], re.compile(sys.argv[2])
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 90
lo, hi = 1, 10**9
if len(sys.argv) > 4:
    lo, hi = (int(x) for x in sys.argv[4].split("-"))
for n, line in enumerate(Path(path).read_text(encoding="utf-8").split("\n"), 1):
    if not lo <= n <= hi:
        continue
    for m in rx.finditer(line):
        a, b = max(0, m.start() - ctx), min(len(line), m.end() + ctx)
        print(f"{n}: …{line[a:m.start()]}[[{m.group(0)}]]{line[m.end():b]}…")
