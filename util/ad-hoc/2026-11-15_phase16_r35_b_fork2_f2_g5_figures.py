# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork2/f2_g5_figures.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F2: list every line, in the given line ranges of a file, that holds a G5-account figure or phrase: 'G5', 'gate
G5', 'home_path_literal', 'Path.home()', 'by hand', 'rewrit', or a number 100-199 next to 'probe'/'files'/'account'.
Prints 'file:line: text' (text cut at 170 characters), dropping any line holding '@'.

    python3 -B f2_g5_figures.py <file> <start>-<end> [<start>-<end> ...]
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path = sys.argv[1]
ranges = [tuple(int(x) for x in r.split("-")) for r in sys.argv[2:]]
pat = re.compile(r"G5|home_path_literal|Path\.home\(\)|by hand|rewrit|\b1[0-9]{2}\b (?:archived )?(?:probes|files)|account (?:at|becomes|stays|is) \d+")
for n, line in enumerate(_p16_lines(path, encoding="utf-8"), 1):
    if not any(a <= n <= b for a, b in ranges):
        continue
    if "@" in line or not pat.search(line):
        continue
    print(f"{path.rsplit('/', 1)[-1]}:{n}: {line.rstrip()[:170]}")
