#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p20_rebuild_prefix_vs_frozen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 20: each of round 7's lane-a `rebuild_prefix/` files against the frozen archived probe of the
same name, as a unified diff (code lines only; these are archived probes, no transcript content).

usage: p20_rebuild_prefix_vs_frozen.py <frozen probe dir>
"""

import difflib
import sys
from pathlib import Path

R7A = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad/lane16PR7A")


def main():
    frozen = Path(sys.argv[1])
    for f in sorted((R7A / "rebuild_prefix").glob("*.py")):
        a = f.read_text(encoding="utf-8").split("\n")
        b = (frozen / f.name).read_text(encoding="utf-8").split("\n")
        d = list(difflib.unified_diff(a, b, "rebuild_prefix/" + f.name, "33d3605e/" + f.name, lineterm="", n=0))
        print(f"== {f.name}: {len(a)} vs {len(b)} lines; {sum(1 for x in d if x[:1] in '+-' and x[:3] not in ('+++', '---'))} changed lines")
        for line in d:
            print("   " + line[:170])


if __name__ == "__main__":
    sys.exit(main())
