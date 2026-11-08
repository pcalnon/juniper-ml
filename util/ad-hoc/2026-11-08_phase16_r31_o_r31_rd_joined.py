# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_rd_joined.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork of round 31's pass (re-derivation): print lines a..b of a file joined as round 31's spec builder joins a GROW
window (each line's text after its prefix, stripped, one space between), so that a phrase pair can be written as it
stands in the joined text, and check that each given phrase occurs exactly once in it. Writes nothing.
    python3 -B tmp/phase16-round31/orch/fork_rd/joined.py <file> <a> <b> <first> <rest> [--phrase TEXT ...]
first/rest: a number of spaces, or q for "> ".
"""

import sys
from pathlib import Path


def prefix(tok):
    return "> " if tok == "q" else " " * int(tok)


args = sys.argv[1:]
phrases = []
if "--phrase" in args:
    i = args.index("--phrase")
    phrases = args[i + 1:]
    args = args[:i]
name, a, b, first, rest = args[0], int(args[1]), int(args[2]), prefix(args[3]), prefix(args[4])
lines = Path(name).read_text(encoding="utf-8").split("\n")
text = " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:b]])
if not phrases:
    print(text)
for p in phrases:
    print(f"{text.count(p)}x: {p[:100]!r}")
