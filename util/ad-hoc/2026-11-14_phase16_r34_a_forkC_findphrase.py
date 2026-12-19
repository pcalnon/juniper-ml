#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkC/findphrase.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A fork C: find a phrase in a file across line wraps (whitespace runs, and a wrap's indentation, count
as one space). Prints the line number where each occurrence starts and up to N characters of normalised context.

usage: findphrase.py <file> <phrase> [context chars, default 160]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


path, phrase = sys.argv[1], sys.argv[2]
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 160
text = _p16_read(path, encoding="utf-8", errors="replace")
# map each normalised character back to its line number
norm, lines = [], []
line = 1
prev_space = False
for ch in text:
    if ch == "\n":
        line += 1
    if ch.isspace():
        if not prev_space:
            norm.append(" ")
            lines.append(line if ch != "\n" else line - 1)
        prev_space = True
    else:
        norm.append(ch)
        lines.append(line)
        prev_space = False
norm = "".join(norm)
want = re.sub(r"\s+", " ", phrase)
start = 0
n = 0
while True:
    k = norm.find(want, start)
    if k < 0:
        break
    n += 1
    a, b = max(0, k - ctx // 3), min(len(norm), k + len(want) + ctx)
    print(f":{lines[k]}  …{norm[a:b]}…")
    start = k + 1
print(f"{n} occurrence(s) of {want[:60]!r} in {path.rsplit('/', 1)[-1]}")
