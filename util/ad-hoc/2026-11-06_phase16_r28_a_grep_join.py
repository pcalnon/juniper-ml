# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'grep_join.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: search files for a regex with each paragraph's lines joined (so a phrase broken across lines is
found), printing the file, the paragraph's first line number and a window of text around each match.
Usage: python3 grep_join.py <regex> <width of context> <file> [<file> ...]
"""

import re
import sys
from pathlib import Path

pat = re.compile(sys.argv[1])
ctx = int(sys.argv[2])
for f in sys.argv[3:]:
    lines = Path(f).read_text(encoding="utf-8").split("\n")
    paras, cur, start = [], [], 1
    for n, ln in enumerate(lines, 1):
        if not ln.strip():
            if cur:
                paras.append((start, " ".join(x.strip() for x in cur)))
            cur = []
            start = n + 1
            continue
        if not cur:
            start = n
        cur.append(ln)
    if cur:
        paras.append((start, " ".join(x.strip() for x in cur)))
    for start, text in paras:
        for m in pat.finditer(text):
            a, b = max(0, m.start() - ctx), min(len(text), m.end() + ctx)
            print(f"{Path(f).name}:{start}: …{text[a:b]}…")
