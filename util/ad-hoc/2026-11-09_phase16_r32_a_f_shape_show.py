# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/show.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print numbered lines of a file with their lengths, indentation visible (Lane 16P-R32A fork).

Usage: python3 -B show.py <file> <first> [<last>] [<first> <last> ...]
"""

import sys
from pathlib import Path


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    args = [int(a) for a in sys.argv[2:]]
    if len(args) == 1:
        args = [args[0], args[0]]
    for i in range(0, len(args), 2):
        a, b = args[i], args[i + 1]
        for n in range(a, b + 1):
            if 1 <= n <= len(lines):
                print(f"{n}[{len(lines[n - 1])}]: {lines[n - 1]!r}"[:400])
        print("--")


if __name__ == "__main__":
    main()
