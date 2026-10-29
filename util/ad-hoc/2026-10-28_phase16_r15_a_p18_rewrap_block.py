#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p18_rewrap_block.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p18: re-wrap a block of lines of one file (all at the first line's indentation) greedily to a
given width, never breaking inside a backtick code span, and print the old block and the new one with their widths.
Usage: p18_rewrap_block.py FILE WRAP START END. Reads only FILE. Writes nothing.
"""

import re
import sys
from pathlib import Path


def tokens(text):
    out, cur, in_code = [], "", False
    for ch in text:
        if ch == "`":
            in_code = not in_code
        if ch == " " and not in_code:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def main(argv):
    path, wrap, start, end = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    block = lines[start - 1 : end]
    indent = re.match(r"^\s*", block[0]).group(0)
    words = tokens(" ".join(x.strip() for x in block))
    out, cur = [], ""
    for w in words:
        cand = (cur + " " + w) if cur else w
        if len(indent) + len(cand) <= wrap or not cur:
            cur = cand
        else:
            out.append(indent + cur)
            cur = w
    out.append(indent + cur)
    print(f"OLD ({', '.join(str(len(x)) for x in block)}):")
    for x in block:
        print(x)
    print(f"NEW ({', '.join(str(len(x)) for x in out)}):")
    for x in out:
        print(x)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
