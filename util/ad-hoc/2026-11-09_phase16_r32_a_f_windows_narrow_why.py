# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/narrow_why.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: for a GROW block that the builder wrapped narrower than its width, show which
continuation line opened a block at each wider width (the reason for the retry), and the lines at the width used.

Usage: python3 -B narrow_why.py <block number> [<block number> ...]   (from this directory)
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_growth as cg  # noqa: E402
import check_windows as cw  # noqa: E402


def main():
    spec = cw.parse_spec(HERE / "r31_spec.txt")
    src = cw.parse_src(HERE / "r31_spec_src.txt")
    for k in map(int, sys.argv[1:]):
        sb, rb = spec[k - 1], src[k - 1]
        first, rest, width = cw.prefix(rb["head"][4]), cw.prefix(rb["head"][5]), int(rb["head"][6])
        text = " ".join(x[len(first if i == 0 else rest):].strip() for i, x in enumerate(sb["new"]))
        print(f"[{k}] {rb['head'][1]} width {width}")
        for w in range(width, width - 11, -1):
            out = cg.my_wrap(text, w, first, rest)
            bad = [(i + 1, ln[:50]) for i, ln in enumerate(out) if i > 0 and cg.opens(ln[len(rest):], rest)]
            print(f"   w={w}: {len(out)} lines; opening lines: {bad}")
            if not bad:
                break


if __name__ == "__main__":
    main()
