#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p02_cite_phase.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 02: every line of a markdown file citing given hex prefixes, with its enclosing '## ' heading.

Usage: p02_cite_phase.py <file> <prefix> [<prefix> ...]
For each prefix prints: line number, the '## ' section it sits in (first 70 chars), and a 160-char window around
the first hit on the line.
"""
import re
import sys
from pathlib import Path


def main() -> int:
    path = Path(sys.argv[1])
    prefixes = sys.argv[2:]
    lines = path.read_text(encoding="utf-8").splitlines()
    section = "(before any ## heading)"
    sec_of = []
    for ln in lines:
        if ln.startswith("## "):
            section = ln[3:73]
        sec_of.append(section)
    for p in prefixes:
        rx = re.compile(r"(?<![0-9a-f])" + re.escape(p) + r"[0-9a-f]*")
        hits = [(i + 1, ln) for i, ln in enumerate(lines) if rx.search(ln)]
        print(f"== {p}: {len(hits)} line(s)")
        for no, ln in hits:
            m = rx.search(ln)
            a = max(0, m.start() - 80)
            b = min(len(ln), m.end() + 80)
            print(f"  :{no} [{sec_of[no - 1][:70]}] ...{ln[a:b]}...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
