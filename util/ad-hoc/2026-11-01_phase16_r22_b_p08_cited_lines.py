#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_cited_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p08: find line citations into the files round 21 changed (h1025, the parent, the ledger, the PR
body draft, the archive record, the CodeQL fixer, the banners), in the frozen texts, and say whether each is dated
("at `<sha>`" within 60 characters after it).

Usage: p08_cited_lines.py <file> [<file> ...]
"""
import re
import sys

TARGET = re.compile(
    r"(h1025(?:'s)?|the parent(?:'s)?|parent|the ledger(?:'s)?|ledger|this ledger(?:'s)?|its own rule, its|"
    r"the PR body(?: draft)?(?:'s)?|PR body|archive record(?:'s)?|the fixer's|r1[2-9][a-z]{1,2}|r20rp|r21rp)"
    r"\s*`(:\d[\d,\- :`]*)"
)
DATED = re.compile(r"at `[0-9a-f]{7,8}`|\(at `[0-9a-f]{7,8}`|both at `[0-9a-f]{7,8}`")


def main():
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
        for i, line in enumerate(lines, 1):
            window = line + " " + (lines[i] if i < len(lines) else "")
            for m in TARGET.finditer(line):
                tail = window[m.end():m.end() + 80]
                dated = bool(DATED.search(tail))
                print(f"{path.rsplit('/', 1)[-1]}:{i}: {m.group(1)} {m.group(2)[:30]} dated={dated}")


if __name__ == "__main__":
    main()
