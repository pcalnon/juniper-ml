#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p13_phase16_citations.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p13: in a file (from a start line), list every citation of a line in h1025, the parent, the PR body
draft, the ledger or a round handoff, with the 90 characters after it, so each can be judged dated or not.

Usage: p13_phase16_citations.py <file> <start line>
"""
import re
import sys

RX = re.compile(r"(h1025|parent|PR body(?: draft)?|ledger|r1[2-9][a-z]{1,2}|r20rp|r21rp)('s)? `(:\d[\d,\- `:]*)")


def main():
    path, start = sys.argv[1], int(sys.argv[2])
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    for i in range(start - 1, len(lines)):
        joined = lines[i] + " " + (lines[i + 1].strip() if i + 1 < len(lines) else "")
        for m in RX.finditer(lines[i]):
            tail = joined[m.end():m.end() + 90]
            print(f"{i + 1}: {m.group(1)}{m.group(2) or ''} `{m.group(3)[:24]}  ->  {tail}")


if __name__ == "__main__":
    main()
