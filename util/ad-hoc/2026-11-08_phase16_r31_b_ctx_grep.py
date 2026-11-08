#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'ctx_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print each match of a pattern in a file with a window of context, the file's paragraphs joined.

Lane 16P-R31B probe. Usage: ctx_grep.py <file> <regex> [<window chars>]
Line numbers are those of the match's first character in the original file.
"""

import re
import sys
from pathlib import Path


def main():
    path = Path(sys.argv[1])
    pat = re.compile(sys.argv[2])
    win = int(sys.argv[3]) if len(sys.argv) > 3 else 160
    text = path.read_text(encoding="utf-8")
    # map char offset -> line number
    starts = [0]
    for i, ch in enumerate(text):
        if ch == "\n":
            starts.append(i + 1)
    import bisect

    flat = text.replace("\n", " ")
    for m in pat.finditer(flat):
        line = bisect.bisect_right(starts, m.start())
        a = max(0, m.start() - win)
        b = min(len(flat), m.end() + win)
        snippet = re.sub(r"\s+", " ", flat[a:b])
        print(f":{line}: …{snippet}…")
        print()


if __name__ == "__main__":
    main()
