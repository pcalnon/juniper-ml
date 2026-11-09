# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/show.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print chosen lines of a file with their lengths, truncated (Lane 16P-R33A, shape fork).

Usage: python3 -B show.py <file> <cut> <n|a-b> [<n|a-b> ...]
"""

import sys
from pathlib import Path


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    cut = int(sys.argv[2])
    for spec in sys.argv[3:]:
        a, _, b = spec.partition("-")
        a = int(a)
        b = int(b) if b else a
        for n in range(a, b + 1):
            t = lines[n - 1] if n <= len(lines) else "<EOF>"
            print(f"{n:6d} [{len(t):4d}] {t[:cut]!r}")


if __name__ == "__main__":
    main()
