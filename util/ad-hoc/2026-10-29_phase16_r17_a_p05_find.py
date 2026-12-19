# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_find.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 05: print every line of the given files that matches a regex, with its number and a window.

Usage: python3 p05_find.py <regex> <before> <after> <file> [<file> ...]
Prints '<file>:<n>: ...' with up to <before> characters before the first match and <after> after it.
"""

import re
import sys
from pathlib import Path

pat = re.compile(sys.argv[1])
before, after = int(sys.argv[2]), int(sys.argv[3])
for f in sys.argv[4:]:
    for n, line in enumerate(Path(f).read_text(encoding="utf-8").split("\n"), start=1):
        m = pat.search(line)
        if m:
            s = max(0, m.start() - before)
            print(f"{Path(f).name[:40]}:{n}: {line[s:m.end() + after]}")
