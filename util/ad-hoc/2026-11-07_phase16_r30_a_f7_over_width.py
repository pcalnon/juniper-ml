# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f7/over_width.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List every line of each file over a width (characters), with its number, length and first characters.

Usage: python3 -I over_width.py <width> <file> [<file> ...]
"""

import sys
from pathlib import Path


def main():
    width = int(sys.argv[1])
    for f in sys.argv[2:]:
        lines = Path(f).read_text(encoding="utf-8").split("\n")
        hits = [(k, len(s), s[:70]) for k, s in enumerate(lines, 1) if len(s) > width]
        print(f"{f}: {len(lines)} lines, {len(hits)} over {width}")
        for k, n, s in hits:
            print(f"  :{k} ({n}) {s}")


if __name__ == "__main__":
    main()
