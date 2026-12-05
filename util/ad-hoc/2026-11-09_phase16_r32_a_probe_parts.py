# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'probe_parts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count archived Phase 12 and Phase 16 probe files in util/ad-hoc listings (Lane 16P-R32A item 4).

Usage: python3 -B probe_parts.py <listing> [<listing> ...]   (each from ``git ls-tree --name-only <rev> util/ad-hoc/``)
"""

import re
import sys
from pathlib import Path

P12 = re.compile(r"_phase12_r\d+_.*\.py$")
P16 = re.compile(r"_phase16_r\d+_.*\.py$")
B16 = re.compile(r"_phase16_r\d+_.*\.bash$")


def main():
    for arg in sys.argv[1:]:
        names = Path(arg).read_text(encoding="utf-8").split()
        p12 = sum(1 for n in names if P12.search(n))
        p16 = sum(1 for n in names if P16.search(n))
        b16 = sum(1 for n in names if B16.search(n))
        print(f"{arg}: phase12 .py {p12}, phase16 .py {p16}, total .py {p12 + p16}, phase16 .bash {b16}")


if __name__ == "__main__":
    main()
