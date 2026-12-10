# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/find.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the lines of a file that contain any of the given literal strings, with line numbers and lengths (Lane
16P-R33A, shape fork). Usage: python3 -B find.py <file> <cut> <literal> [<literal> ...]
"""

import sys
from pathlib import Path


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    cut = int(sys.argv[2])
    for n, ln in enumerate(lines, 1):
        for lit in sys.argv[3:]:
            if lit in ln:
                k = ln.index(lit)
                a = max(0, k - cut // 2)
                print(f"{n:6d} [{len(ln):4d}] {lit!r}: ...{ln[a:a + cut]}")
                break


if __name__ == "__main__":
    main()
