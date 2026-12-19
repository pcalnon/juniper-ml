# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p18_g5_fix_text.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 18: the exact replacement text for h1025's G5 bullet with its total stated.

Reads frozen h1025 :68-74, applies one phrase change ("It refused 70 archived probes, six of round 8's," ->
"It refused 86 archived probes: 70 of 2026-10-10, six of round 8's,"), rewraps at 118 with '- ' / '  ' and code spans
kept whole, and prints the lines with their widths and backtick counts, and whether only that phrase's words changed.

Usage: python3 p18_g5_fix_text.py <frozen h1025>
"""

import re
import sys
import textwrap
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
chunk = lines[67:74]
text = " ".join(x.strip() for x in chunk)
old, new = "It refused 70 archived probes, six of round 8's,", "It refused 86 archived probes: 70 of 2026-10-10, six of round 8's,"
assert text.count(old) == 1
fixed = text.replace(old, new, 1)
NB = " "
prot = re.sub(r"`[^`]*`", lambda m: m.group(0).replace(" ", NB), fixed)
out = [x.replace(NB, " ") for x in textwrap.wrap(prot, width=118, initial_indent="", subsequent_indent="  ", break_long_words=False, break_on_hyphens=False)]
print(f"words: old+phrase == new: {' '.join(out).split() == fixed.split()}")
for k, x in enumerate(out):
    print(f"{68 + k} ({len(x)}) bt={x.count('`')}")
print("\n".join(out))
