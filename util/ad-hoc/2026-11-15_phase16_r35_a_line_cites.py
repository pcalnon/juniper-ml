# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'line_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R35A: list a Markdown file's line cites (`:N`, `:N-M`, `file:N`, `line N`, `lines N to M`), skipping clock
times (HH:MM or HH:MM:SS) and dates; prints each with 40 characters of context before it.
Usage: python3 -B line_cites.py <file>
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


text = _p16_read(sys.argv[1], encoding="utf-8")
pat = re.compile(r"(?<![0-9:])(?:[\w./-]*)(?::\d+(?:-\d+)?)(?![0-9:])|\blines? \d+(?:(?: to |-)\d+)?")
for n, ln in enumerate(text.split("\n"), 1):
    for m in pat.finditer(ln):
        s = m.group(0)
        if re.fullmatch(r"\d{1,2}:\d{2}(:\d{2})?Z?", s) or re.search(r"\d:\d\d$", s) and re.match(r"\d", s):
            continue
        ctx = ln[max(0, m.start() - 40):m.end()]
        print(f"{n}: {s!r}  ...{ctx}")
