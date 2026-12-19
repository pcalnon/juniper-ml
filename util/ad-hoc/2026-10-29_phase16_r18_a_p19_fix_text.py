# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p19_fix_text.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compose a proposed replacement for a paragraph: join a file's line range, apply phrase replacements given as
OLD=>NEW arguments, and rewrap at the widest width from <width> down to <width>-10 with no line holding an odd number
of backticks and no continuation line opening a block. Prints the replacement with widths.

Usage: python3 p19_fix_text.py <file> <first>-<last> <first indent> <rest indent> <width> ['OLD=>NEW' ...]
"""

import re
import sys
import textwrap
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
a, b = (int(x) for x in sys.argv[2].split("-"))
fi, ri, width = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
old = lines[a - 1:b]
text = " ".join([old[0][fi:].strip()] + [x[ri:].strip() for x in old[1:]])
for pair in sys.argv[6:]:
    o, n = pair.split("=>", 1)
    if text.count(o) != 1:
        raise SystemExit(f"phrase occurs {text.count(o)} times: {o!r}")
    text = text.replace(o, n, 1)
for w in range(width, width - 11, -1):
    out = textwrap.wrap(text, width=w, initial_indent=" " * fi, subsequent_indent=" " * ri, break_long_words=False, break_on_hyphens=False)
    opens = any(re.match(r"([-*+] |#|\d+[.)] |>|\|)", x[ri:]) for x in out[1:])
    if not opens and not any(x.count("`") % 2 for x in out):
        break
else:
    raise SystemExit("no clean width")
print(f"width {w}")
for x in out:
    print(f"({len(x):3d}) {x}")
