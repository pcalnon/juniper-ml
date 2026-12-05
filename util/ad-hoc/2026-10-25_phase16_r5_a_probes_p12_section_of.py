#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p12_section_of.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the ## and ### headings governing a line of a markdown file, and the lines of a range matching a pattern.

Usage: p12_section_of.py FILE LINE [FROM TO PATTERN]
"""
import re
import sys
from pathlib import Path


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    target = int(sys.argv[2])
    h2 = h3 = None
    for i, ln in enumerate(lines[:target], 1):
        if ln.startswith("## "):
            h2, h3 = (i, ln), None
        elif ln.startswith("### "):
            h3 = (i, ln)
    print("H2:", h2[0] if h2 else None, (h2[1][:200] if h2 else ""))
    print("H3:", h3[0] if h3 else None, (h3[1][:200] if h3 else ""))
    if len(sys.argv) > 5:
        a, b, pat = int(sys.argv[3]), int(sys.argv[4]), re.compile(sys.argv[5])
        for i in range(a, b + 1):
            if pat.search(lines[i - 1]):
                print(f"{i}: {lines[i - 1][:220]}")


if __name__ == "__main__":
    main()
