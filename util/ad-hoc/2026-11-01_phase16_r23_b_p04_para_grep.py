#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23B (adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_para_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23B probe 04: search files with each paragraph (or list item) JOINED, so a phrase that wraps across
lines is found. Prints, for each hit, the file, the paragraph's first and last line numbers, and a window of the joined
text around the hit (width chars each side).

A paragraph ends at a blank line, and a new list item ("- ", "* ", "N. " after optional indent, or "> " quote lines
are joined as one block). Usage:
    python3 p04_para_grep.py <regex> <width> <file> [<file> ...]
"""

import re
import sys

ITEM = re.compile(r"^\s*(?:[-*]|\d+\.)\s")


def paragraphs(lines):
    start = None
    buf = []
    for i, ln in enumerate(lines, 1):
        s = ln.rstrip("\n")
        if not s.strip():
            if buf:
                yield start, i - 1, buf
            start, buf = None, []
            continue
        if buf and ITEM.match(s):
            yield start, i - 1, buf
            start, buf = None, []
        if start is None:
            start = i
        body = s.lstrip()
        if body.startswith("> "):
            body = body[2:]
        elif body == ">":
            body = ""
        buf.append(body)
    if buf:
        yield start, len(lines), buf


def main():
    rx = re.compile(sys.argv[1], re.IGNORECASE)
    width = int(sys.argv[2])
    for path in sys.argv[3:]:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
        for a, b, buf in paragraphs(lines):
            text = " ".join(buf)
            for m in rx.finditer(text):
                lo = max(0, m.start() - width)
                hi = min(len(text), m.end() + width)
                print(f"{path}:{a}-{b}: ...{text[lo:hi]}...")


if __name__ == "__main__":
    main()
