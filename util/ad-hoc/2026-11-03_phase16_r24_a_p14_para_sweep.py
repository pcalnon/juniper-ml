# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_para_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: search files with each paragraph's lines joined (so a phrase wrapped over two lines is found),
printing file, the paragraph's first line number and a window around each hit.

Usage: python3 p14_para_sweep.py <regex> <dir or file> [...]
"""

import re
import sys
from pathlib import Path


def paragraphs(lines):
    start, buf = None, []
    for i, ln in enumerate(lines, 1):
        if ln.strip():
            if start is None:
                start = i
            buf.append(re.sub(r"^\s*(?:> ?)?", "", ln))
        else:
            if buf:
                yield start, " ".join(buf)
            start, buf = None, []
    if buf:
        yield start, " ".join(buf)


def main():
    rx = re.compile(sys.argv[1])
    files = []
    for a in sys.argv[2:]:
        p = Path(a)
        files += sorted(q for q in p.rglob("*.md")) if p.is_dir() else [p]
    for f in files:
        lines = f.read_text(encoding="utf-8").split("\n")
        for start, text in paragraphs(lines):
            for m in rx.finditer(text):
                a = max(0, m.start() - 70)
                print(f"{f.name}:{start}: …{text[a:m.end() + 50]}…")


if __name__ == "__main__":
    main()
