# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/rx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Search a file for a Python regex over its text joined line by line (a match may span lines), printing each
match's starting line number and the match itself with up to W characters of context on each side, newlines shown
as ' / ' (Lane 16P-R32A, f_facts).

Usage: python3 -B rx.py <file> <regex> [<from line> <to line>] [--w W]
"""

import re
import sys
from pathlib import Path


def main():
    args = sys.argv[1:]
    w = 100
    if "--w" in args:
        i = args.index("--w")
        w = int(args[i + 1])
        del args[i : i + 2]
    path, rx = args[0], args[1]
    lo = int(args[2]) if len(args) > 2 else 1
    hi = int(args[3]) if len(args) > 3 else 10**9
    text = Path(path).read_text(encoding="utf-8")
    starts = [0]
    for m in re.finditer("\n", text):
        starts.append(m.end())
    import bisect

    for m in re.finditer(rx, text):
        ln = bisect.bisect_right(starts, m.start())
        if lo <= ln <= hi:
            a = max(0, m.start() - w)
            b = min(len(text), m.end() + w)
            s = text[a:b].replace("\n", " / ")
            print(f":{ln}: ...{s}...")


if __name__ == "__main__":
    main()
