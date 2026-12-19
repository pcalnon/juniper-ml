# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_rewrap_trial.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 17: trial rewraps of frozen line ranges, to judge whether a short or narrow wrap had a cause.

For each <first>-<last> range of the file: join the lines (indentation stripped), rewrap at <width> with the range's
first line's indentation (and the same for the rest), keeping code spans whole (a code span with spaces is protected
by joining its words with U+00A0 before wrapping), and print each new line's width and backtick count, the last line's
width, and whether the words are unchanged.

Usage: python3 p17_rewrap_trial.py <file> <width> <first>-<last> [<first>-<last> ...]
"""

import re
import sys
import textwrap
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
width = int(sys.argv[2])
NBSP = " "
for spec in sys.argv[3:]:
    a, b = (int(x) for x in spec.split("-"))
    chunk = lines[a - 1:b]
    ind = len(chunk[0]) - len(chunk[0].lstrip(" "))
    rest_ind = len(chunk[1]) - len(chunk[1].lstrip(" ")) if len(chunk) > 1 else ind
    text = " ".join(x.strip() for x in chunk)
    protected = re.sub(r"`[^`]*`", lambda m: m.group(0).replace(" ", NBSP), text)
    out = textwrap.wrap(protected, width=width, initial_indent=" " * ind, subsequent_indent=" " * rest_ind, break_long_words=False, break_on_hyphens=False)
    out = [x.replace(NBSP, " ") for x in out]
    same = " ".join(out).split() == text.split()
    print(f"== {spec}: {len(chunk)} lines -> {len(out)}; words unchanged: {same}")
    for k, x in enumerate(out):
        print(f"  {a + k:6d} ({len(x):3d}) bt={x.count('`')} {x.strip()[:100]!r}")
    if "--full" in sys.argv[2:3] or Path(sys.argv[1] + ".full").exists():
        pass
    full = Path(__file__).with_name(f"p17_full_{Path(sys.argv[1]).stem[:20]}_{a}-{b}.txt")
    full.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"  full text: {full.name}")
