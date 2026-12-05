#!/usr/bin/env python3
# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20B (adversarial on round 19's changes, and on what the trio's stop and main's move make of the artifact: the f039 relaunch's bar, revert with apply, the census's screenshots and TMPDIR, the reads of #2360's request and the re-arm, option 3's precondition, the G5 account, the banners and the citations by section) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_trio_terms.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20B probe p03: lines naming the trio, its pids, guards, logs or the legs' backends.

Usage: p03_trio_terms.py FILE [FIRST_LINE LAST_LINE]
Prints line number and line for every line matching one of the patterns, within the
optional line range. Reads only the file given.
"""
import re
import sys

PATTERNS = [
    r"\btrio\b", r"2856834", r"2857489", r"2858037", r"2904570", r"2904571",
    r"e2e-trio-2026-09-22", r"system\.log", r"juniper-canopy\.log", r"juniper-cascor\.log",
    r"juniper-data\.log", r"\bseven\b", r"\b7 guard", r"guarded", r":8051", r":8101", r":8202",
    r"\bO13\b", r"still serve", r"still write", r"still run",
]
RX = re.compile("|".join(PATTERNS))


def main():
    path = sys.argv[1]
    lo = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    hi = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if lo <= n <= hi and RX.search(line):
                print(f"{n}: {line.rstrip()}")


if __name__ == "__main__":
    main()
