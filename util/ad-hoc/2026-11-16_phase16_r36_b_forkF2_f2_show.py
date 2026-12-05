#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF2/f2_show.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 helper: print lines A..B of a file with line numbers, masking any line that holds '@'.

Usage: f2_show.py <file> <A> <B> [--grep REGEX]
With --grep, print only matching lines in the range (masked if they hold '@').
"""
import re
import sys


def main():
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    rx = None
    if "--grep" in sys.argv:
        rx = re.compile(sys.argv[sys.argv.index("--grep") + 1])
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            if n < a:
                continue
            if n > b:
                break
            line = line.rstrip("\n")
            if rx and not rx.search(line):
                continue
            if "@" in line:
                line = "<line holding @ masked>"
            print(f"{n}\t{line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
