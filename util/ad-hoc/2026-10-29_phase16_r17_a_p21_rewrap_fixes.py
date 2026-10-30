# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p21_rewrap_fixes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 21: rewrap the short-line paragraphs' tails as the archived generator would (textwrap at the
width, retried narrower while a line has an odd number of backticks), to give exact replacement text.

Usage: python3 p21_rewrap_fixes.py <file> <first> <last> <indent first> <indent rest> <width>
Prints the old lines, the new lines with their widths, and whether the words are unchanged.
"""

import sys
import textwrap
from pathlib import Path

f, a, b, fi, ri, width = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
lines = Path(f).read_text(encoding="utf-8").split("\n")
old = lines[a - 1:b]
text = " ".join(ln.strip() for ln in old)
for w in range(width, width - 11, -1):
    out = textwrap.wrap(text, width=w, initial_indent=" " * fi, subsequent_indent=" " * ri, break_long_words=False, break_on_hyphens=False)
    if not any(ln.count("`") % 2 for ln in out):
        break
print("old:")
for ln in old:
    print(f"  ({len(ln):3d}) {ln}")
print(f"new (width {w}):")
for ln in out:
    print(f"  ({len(ln):3d}) {ln}")
print("words unchanged:", text.split() == " ".join(out).split())
