# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/rx_tree.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run a regex over every file under a tree (Lane 16P-R32A, f_facts), printing file:line and context (newlines as
' / ').

Usage: python3 -B rx_tree.py <tree> <regex> [--w W] [--glob '*.md']
"""

import bisect
import re
import sys
from pathlib import Path


def main():
    args = sys.argv[1:]
    w, glob = 100, "*"
    if "--w" in args:
        i = args.index("--w")
        w = int(args[i + 1])
        del args[i : i + 2]
    if "--glob" in args:
        i = args.index("--glob")
        glob = args[i + 1]
        del args[i : i + 2]
    root, rx = Path(args[0]), re.compile(args[1])
    for p in sorted(root.rglob(glob)):
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        starts = [0] + [m.end() for m in re.finditer("\n", text)]
        for m in rx.finditer(text):
            ln = bisect.bisect_right(starts, m.start())
            a, b = max(0, m.start() - w), min(len(text), m.end() + w)
            print(f"{p.relative_to(root)}:{ln}: ...{text[a:b].replace(chr(10), ' / ')}...")


if __name__ == "__main__":
    main()
