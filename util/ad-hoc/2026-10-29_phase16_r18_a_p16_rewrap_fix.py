# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_rewrap_fix.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap a line range of a file as one paragraph at a width (first-line and continuation indents as given), the way
round 15's generator does (textwrap, no long-word or hyphen breaks), and print the result with each line's width and
whether any line has an odd number of backticks; also check the words are unchanged.

Usage: python3 p16_rewrap_fix.py <file> <first>-<last> <first indent> <rest indent> <width>
"""

import sys
import textwrap
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
a, b = (int(x) for x in sys.argv[2].split("-"))
fi, ri, width = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
old = lines[a - 1:b]
text = " ".join([old[0][fi:].strip()] + [x[ri:].strip() for x in old[1:]])
for w in range(width, width - 11, -1):
    out = textwrap.wrap(text, width=w, initial_indent=" " * fi, subsequent_indent=" " * ri, break_long_words=False, break_on_hyphens=False)
    if not any(x.count("`") % 2 for x in out):
        break
print(f"width used {w}; words unchanged: {' '.join(old).split() == ' '.join(out).split()}; odd-backtick lines: {[k for k, x in enumerate(out) if x.count('`') % 2]}")
for x in out:
    print(f"({len(x):3d}) {x}")
