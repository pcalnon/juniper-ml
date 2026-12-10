#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_report_chars.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 06: each lane section's stated character count in a report archive, against its text.

A lane section runs from the line after its `*agent ... · N chars*` line to the `---` line that ends it. Prints the
stated N and the character counts of that body under a few trimming rules.

usage: p06_report_chars.py <archive.md>
"""

import re
import sys


def main():
    with open(sys.argv[1], encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    i = 0
    while i < len(lines):
        m = re.match(r"^\*agent .*· (\d+) chars\*$", lines[i])
        if not m:
            i += 1
            continue
        stated = int(m.group(1))
        j = i + 1
        while j < len(lines) and lines[j] != "---":
            j += 1
        body = "\n".join(lines[i + 1:j])
        print(f"header line {i + 1}: stated={stated} body_raw={len(body)} body_strip={len(body.strip())} body_strip_plus_nl={len(body.strip()) + 1}")
        i = j


if __name__ == "__main__":
    sys.exit(main())
