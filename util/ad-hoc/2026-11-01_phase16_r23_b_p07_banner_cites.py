#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23B (adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_banner_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23B probe 07: print every backticked line citation (`:N`, `:N-M`) in each file's banner (the leading
block of `> ` lines after the title), with 60 characters of joined context before and after.

Usage: python3 p07_banner_cites.py <file> [<file> ...]
"""

import re
import sys

CITE = re.compile(r"`:\d+(?:-\d+)?`")


def banner(lines):
    out, started = [], False
    for i, ln in enumerate(lines, 1):
        if ln.startswith(">"):
            started = True
            out.append((i, ln[1:].strip()))
        elif started:
            break
    return out


def main():
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
        b = banner(lines)
        if not b:
            print(f"{path}: NO BANNER")
            continue
        text = " ".join(t for _, t in b)
        print(f"{path}: banner lines {b[0][0]}-{b[-1][0]}, {len(text)} chars")
        for m in CITE.finditer(text):
            print(f"   {m.group(0)} ...{text[max(0, m.start() - 90): m.end() + 50]}...")


if __name__ == "__main__":
    main()
