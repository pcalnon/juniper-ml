# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: search files for a fixed string (or a regex with -E), printing file:line and a window of
the line around each hit. Usage: python3 p06_grep.py [-E] <pattern> <width> <file> [<file> ...]
"""

import re
import sys
from pathlib import Path


def main():
    args = sys.argv[1:]
    rx = args[0] == "-E"
    if rx:
        args = args[1:]
    pat, width, files = args[0], int(args[1]), args[2:]
    cre = re.compile(pat) if rx else None
    for f in files:
        p = Path(f)
        if p.is_dir():
            paths = sorted(q for q in p.rglob("*") if q.is_file())
        else:
            paths = [p]
        for q in paths:
            try:
                lines = q.read_text(encoding="utf-8").split("\n")
            except (UnicodeDecodeError, OSError):
                continue
            for n, ln in enumerate(lines, 1):
                hits = [m.start() for m in cre.finditer(ln)] if rx else [i for i in range(len(ln)) if ln.startswith(pat, i)]
                for h in hits:
                    a = max(0, h - width)
                    print(f"{q}:{n}: …{ln[a:h + len(pat) + width]}…")


if __name__ == "__main__":
    main()
