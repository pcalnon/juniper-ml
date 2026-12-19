#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_age_prefix_context.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 15: describe each occurrence of the age secret-key prefix in a file WITHOUT printing what follows
it: the length of the key-alphabet run right after the prefix (a real key has 59 characters there), and the line's
text with the prefix and any following run replaced by a mask. Also says whether the same line exists in a second file.

usage: p15_age_prefix_context.py <file> [<earlier copy of the file>]
"""

import re
import sys
from pathlib import Path

PREFIX = "AGE-SECRET-" + "KEY-"


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    earlier = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n") if len(sys.argv) > 2 else None
    for i, line in enumerate(lines, 1):
        k = line.find(PREFIX)
        while k != -1:
            run = re.match(r"[0-9A-Z]*", line[k + len(PREFIX):]).group(0)
            masked = re.sub(re.escape(PREFIX) + r"[0-9A-Z]*", "<AGE-PREFIX+run>", line)
            print(f"line {i}: run after prefix {len(run)} chars; masked line: {masked[:400]!r}")
            if earlier is not None:
                print(f"    same line present in the earlier copy: {line in earlier}")
            k = line.find(PREFIX, k + 1)


if __name__ == "__main__":
    sys.exit(main())
