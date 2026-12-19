# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_seam_fix.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: compute exact replacement lines for two window seams at da8a682d by rewrapping, with round
23's builder's wrap(), the lines from the seam to the paragraph's end (the old text and the new, for a report).

Usage: python3 p17_seam_fix.py <builder.py> <file> <first> <last> <indent> <width>
"""

import importlib.util
import sys
from pathlib import Path


def main():
    spec = importlib.util.spec_from_file_location("b23", sys.argv[1])
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    lines = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
    a, z, ind, width = int(sys.argv[3]), int(sys.argv[4]), " " * int(sys.argv[5]), int(sys.argv[6])
    old = lines[a - 1:z]
    text = " ".join(ln.strip() for ln in old)
    new = b.wrap(text, width, ind, ind)
    print("OLD:")
    for k, ln in enumerate(old, a):
        print(f"  {k} ({len(ln)}) {ln}")
    print("NEW:")
    for ln in new:
        print(f"  ({len(ln)}) {ln}")
    print(f"tokens equal: {b.tokens(text) == b.tokens(' '.join(x.strip() for x in new))}; lines {len(old)} -> {len(new)}")


if __name__ == "__main__":
    main()
