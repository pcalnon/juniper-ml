#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p15_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p15: list backticked line citations of four or five digits (`:NNNN`, `:NNNN-NNNN`) in a file
from a given line on, with 70 characters before each, so citations into the long ledger and the parent can be
attributed and checked for a date ("at <sha>").

Usage: p15_cites.py <file> <from-line> [<min-digits>]"""
import re
import sys
from pathlib import Path


def main(argv):
    path, start = Path(argv[1]), int(argv[2])
    mind = int(argv[3]) if len(argv) > 3 else 4
    rx = re.compile(r"`:(\d{%d,5})(?:-(\d{1,5}))?`" % mind)
    lines = path.read_text(encoding="utf-8").split("\n")
    for i, ln in enumerate(lines[start - 1:], start):
        for m in rx.finditer(ln):
            pre = (lines[i - 2] if i >= 2 else "")[-40:] + " " + ln[: m.start()]
            print(f"{i}: …{pre[-110:]}{m.group(0)}{ln[m.end():m.end() + 30]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
