# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_lstree_to_listing.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p11: turn ``git ls-tree -r <rev>`` outputs into the blob listings the Phase 16 archive tools read
(``<oid> <path>`` per line, blobs only), named ``blobs_ml_<rev>.txt`` so the by-blob tool takes ``<rev>`` as the head.

Usage: python3 p11_lstree_to_listing.py <out dir> <lstree_<rev>.txt> [...]
"""

import sys
from pathlib import Path

out = Path(sys.argv[1])
for src in sys.argv[2:]:
    rev = Path(src).stem.split("_")[-1]
    rows = []
    for ln in Path(src).read_text(encoding="utf-8").split("\n"):
        if not ln:
            continue
        meta, path = ln.split("\t", 1)
        _mode, typ, oid = meta.split()
        if typ == "blob":
            rows.append(f"{oid} {path}")
    (out / f"blobs_ml_{rev}.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(rev, len(rows))
