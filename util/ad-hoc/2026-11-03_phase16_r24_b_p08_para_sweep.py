#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_para_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p08: sweep markdown files with each paragraph (and each list item / block-quote run) joined into one
line, and print every joined paragraph matching a regex, with its file, first line number and a snippet around each
match. Usage: p08_para_sweep.py <regex> <files...>"""

import re
import sys
from pathlib import Path


def paragraphs(text):
    """Yield (first_line_no, joined_text). A paragraph ends at a blank line, at a new list item, or at a heading."""
    cur, start = [], None
    item = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+")
    for i, ln in enumerate(text.splitlines(), 1):
        raw = ln.rstrip()
        stripped = raw.lstrip("> ").strip() if raw.startswith(">") else raw.strip()
        new_block = not stripped or item.match(raw.lstrip("> ") if raw.startswith(">") else raw) or stripped.startswith("#")
        if new_block and cur:
            yield start, " ".join(cur)
            cur, start = [], None
        if stripped:
            if start is None:
                start = i
            cur.append(stripped)
    if cur:
        yield start, " ".join(cur)


def main():
    pat = re.compile(sys.argv[1], re.I)
    for f in sys.argv[2:]:
        name = Path(f).name
        for ln, para in paragraphs(Path(f).read_text(errors="replace")):
            for m in pat.finditer(para):
                a, b = max(0, m.start() - 160), m.end() + 160
                print(f"{name}:{ln}: ...{para[a:b]}...")


if __name__ == "__main__":
    main()
