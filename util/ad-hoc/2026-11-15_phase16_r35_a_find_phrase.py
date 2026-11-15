# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'find_phrase.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R35A: find a phrase in a file even across line breaks (whitespace runs collapse), printing the line
numbers it spans and the 220 characters around it. Usage: python3 -B find_phrase.py <file> <phrase> [...]
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


path, phrases = sys.argv[1], sys.argv[2:]
raw = _p16_read(path, encoding="utf-8")
starts, pos = [], 0
for ln in raw.split("\n"):
    starts.append(pos)
    pos += len(ln) + 1
flat = re.sub(r"\s+", " ", raw)
# map flat offsets back: build index of raw offsets for each flat char
idx, j, prev_space = [], 0, False
for i, ch in enumerate(raw):
    if ch.isspace():
        if not prev_space:
            idx.append(i)
        prev_space = True
    else:
        idx.append(i)
        prev_space = False
for ph in phrases:
    for m in re.finditer(re.escape(ph), flat):
        a, b = idx[m.start()], idx[min(m.end(), len(idx) - 1)]
        la = sum(1 for s in starts if s <= a)
        lb = sum(1 for s in starts if s <= b)
        ctx = flat[max(0, m.start() - 110):m.end() + 110]
        print(f"{ph!r} at lines {la}-{lb}: ...{ctx}...")
