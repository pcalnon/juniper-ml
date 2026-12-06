# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork2/f2_print_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F2: print given 1-based lines of a text file in full, wrapped at 160 columns, dropping any line holding '@'.

    python3 -B f2_print_lines.py <file> <n> [<n> ...]
"""

import sys
import textwrap


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path = sys.argv[1]
want = {int(a) for a in sys.argv[2:]}
for n, line in enumerate(_p16_lines(path, encoding="utf-8", errors="replace"), 1):
    if n not in want:
        continue
    line = line.rstrip("\n")
    if "@" in line:
        print(f"--- line {n}: holds '@', not printed ({len(line)} chars)")
        continue
    print(f"--- line {n} ({len(line)} chars)")
    for w in textwrap.wrap(line, 160):
        print(w)
