#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF1/f1_phrase_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 of Lane 16P-R36B: print each line of a file (from an optional start line) that holds one of the given
regular expressions, with its number and up to 220 characters around the first match.  Lines holding '@' are masked.

Usage: f1_phrase_lines.py <file> <start-line> <regex> [<regex> ...]
"""
import re
import sys


def main():
    path, start = sys.argv[1], int(sys.argv[2])
    pats = [re.compile(p) for p in sys.argv[3:]]
    with open(path, encoding="utf-8") as fh:
        for ln, line in enumerate(fh, 1):
            if ln < start:
                continue
            for p in pats:
                m = p.search(line)
                if m:
                    if "@" in line:
                        print(f"{ln}: <line holding @ masked>")
                    else:
                        s = max(0, m.start() - 100)
                        print(f"{ln}: {line[s:m.end() + 100].rstrip()}")
                    break
    return 0


if __name__ == "__main__":
    sys.exit(main())
