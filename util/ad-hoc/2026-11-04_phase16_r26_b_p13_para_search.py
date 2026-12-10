#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p13_para_search.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p13: search files with each paragraph (or list item) joined onto one line, case-insensitively,
for regular expressions; print file, the paragraph's first line number, and a window around each match.

Usage: p13_para_search.py <regex> <width> <file> [<file> ...]"""
import re
import sys
from pathlib import Path


def paragraphs(text):
    lines = text.split("\n")
    buf, start = [], None
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        new_item = bool(re.match(r"^(\s*[-*]|\s*\d+\.)\s", ln)) or s.startswith("#") or s.startswith("|")
        if not s or new_item:
            if buf:
                yield start, " ".join(buf)
            buf, start = ([], None)
            if not s:
                continue
        if start is None:
            start = i
        buf.append(s.lstrip("> ").strip() if s.startswith(">") else s)
    if buf:
        yield start, " ".join(buf)


def main(argv):
    rx = re.compile(argv[1], re.I)
    width = int(argv[2])
    for f in argv[3:]:
        text = Path(f).read_text(encoding="utf-8")
        for start, para in paragraphs(text):
            for m in rx.finditer(para):
                a, b = max(0, m.start() - width), min(len(para), m.end() + width)
                print(f"{Path(f).name}:{start}: …{para[a:b]}…")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
