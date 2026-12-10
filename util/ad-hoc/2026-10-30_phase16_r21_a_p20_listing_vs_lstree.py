# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p20_listing_vs_lstree.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 20: does a blob listing (``<blob> <path>`` per line) equal ``git ls-tree -r`` output
(``<mode> blob <blob>\\t<path>``) as a set of (blob, path) pairs?

Usage: python3 p20_listing_vs_lstree.py <listing> <ls-tree output>
"""

import sys
from pathlib import Path

lst = set()
for ln in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"):
    if ln.strip():
        b, _, p = ln.partition(" ")
        lst.add((b, p))
tree = set()
for ln in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n"):
    if ln.strip():
        meta, _, p = ln.partition("\t")
        parts = meta.split()
        if parts[1] == "blob":
            tree.add((parts[2], p))
print(f"listing {len(lst)}, ls-tree blobs {len(tree)}, equal {lst == tree}, only listing {len(lst - tree)}, only tree {len(tree - lst)}")
