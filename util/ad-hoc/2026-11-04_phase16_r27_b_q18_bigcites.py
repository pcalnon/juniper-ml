#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q18_bigcites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: list backticked line citations `:N` / `:N-M` with N >= 500 in the given
files (extracted from git objects), with 90 characters of context before and 40 after, and say
whether a commit sha appears within the 160 characters after the citation (a dated citation).
Only lines in [lo, hi] are scanned when given as file:lo:hi.
Usage: q18_bigcites.py <file[:lo:hi]> [...]
"""
import re
import sys
from pathlib import Path

CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
SHA = re.compile(r"`[0-9a-f]{8}`")


def main():
    for spec in sys.argv[1:]:
        parts = spec.split(":")
        name = parts[0]
        lo = int(parts[1]) if len(parts) > 1 else 1
        hi = int(parts[2]) if len(parts) > 2 else 10**9
        lines = Path(name).read_text(encoding="utf-8").split("\n")
        for i, line in enumerate(lines, 1):
            if i < lo or i > hi:
                continue
            for m in CITE.finditer(line):
                n = int(m.group(1))
                if n < 500 or n in (8050, 8051, 8052, 8053, 8058, 8059, 8100, 8101, 8200, 8201, 8202, 8210, 8211, 8212):
                    continue
                joined = " ".join(lines[i - 2: i + 2])
                pos = joined.find(m.group(0))
                after = joined[pos: pos + 160]
                print(f"{name}:{i}: {m.group(0)} dated={bool(SHA.search(after))} | {joined[max(0, pos - 90): pos + 40]}")


if __name__ == "__main__":
    main()
