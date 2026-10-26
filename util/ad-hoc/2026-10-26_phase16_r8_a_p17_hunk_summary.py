#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_hunk_summary.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 17: summarise each hunk of a `git diff -U0` file by its header and first changed lines.

usage: p17_hunk_summary.py <diff file> [max lines per hunk]
"""

import sys
from pathlib import Path


def main():
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    h = n = 0
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@"):
            h += 1
            n = 0
            print(f"== hunk {h}: {line[:90]}")
        elif line.startswith(("+", "-")) and not line.startswith(("+++", "---")):
            n += 1
            if n <= limit:
                print("   " + line[:150])


if __name__ == "__main__":
    sys.exit(main())
