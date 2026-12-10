#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/safecat.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Print a file's lines [first, last], dropping every line that holds an email-shaped string (and saying how many).

Usage: safecat.py <file> [first] [last] [width]
Lines holding '@' that are not email-shaped (a doubled-at-sign placeholder, a decorator) are kept. Lines longer than
width (default 0 = no cut) are cut with a marker.
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def main():
    path = sys.argv[1]
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    last = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
    width = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    dropped = 0
    for i, line in enumerate(_p16_lines(path, encoding="utf-8", errors="replace"), 1):
        if i < first or i > last:
            continue
        line = line.rstrip("\n")
        if EMAIL.search(line):
            dropped += 1
            print(f"{i}: <line dropped: email shape>")
            continue
        if width and len(line) > width:
            line = line[:width] + f" …[+{len(line) - width}]"
        print(f"{i}: {line}")
    if dropped:
        print(f"({dropped} email-shaped lines dropped)")


if __name__ == "__main__":
    main()
