# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'g5_account_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: find every statement of the G5 account in the given files, with paragraphs joined, and print each
match with its line number and some context.

Usage: python3 g5_account_grep.py <file> ...
"""

import re
import sys
from pathlib import Path

PAT = re.compile(
    r"(G5 account[^.;]{0,80}|the tool's \d+[^.;]{0,40}|\d+ by the tool|refused \d+ archived|makes \d+ files|\(\d+ probes: 70|"
    r"\d+ \(\d+ by the tool|account (?:becomes|at|of) \d+|\b9[0-9] archived probes|\b8[0-9] reversible)"
)

for path in sys.argv[1:]:
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    for n, ln in enumerate(lines, 1):
        # Join the line with its neighbours so a statement broken over lines is still found.
        window = " ".join(x.strip() for x in lines[n - 1:n + 1])
        for m in PAT.finditer(window):
            if m.start() < len(lines[n - 1].strip()):
                s = max(0, m.start() - 60)
                print(f"{Path(path).name}:{n}: …{window[s:m.end() + 40]}…")
