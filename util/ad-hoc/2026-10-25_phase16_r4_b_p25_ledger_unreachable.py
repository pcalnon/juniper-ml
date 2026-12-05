#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p25_ledger_unreachable.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 25, step 2: of the ledger's backticked hex tokens that are juniper-ml commits on this host,
which are reachable from no ref (freeze/revlist_all.txt), and of those which a reflog still holds
(freeze/revlist_reflog.txt). Prints each with the first ledger line citing it, and whether the parent's A6 names it.
"""
import json
import sys
from pathlib import Path

D = Path(sys.argv[1]) / "freeze"
first = json.loads((D / "ledger_hex_first_line.json").read_text(encoding="utf-8"))
allc = set((D / "revlist_all.txt").read_text().split())
refl = set((D / "revlist_reflog.txt").read_text().split())
parent = (D / "h_parent.md").read_text(encoding="utf-8")
a6 = parent[parent.index("**A6 (ledger item 15"): parent.index("**A7 (ledger Phase 9 items")]
rows = []
for ln in (D / "ledger_hex_catfile.txt").read_text().splitlines():
    parts = ln.split()
    if len(parts) >= 2 and parts[1] == "commit":
        full = parts[0]
        tok = next(t for t in first if full.startswith(t))
        if full not in allc:
            rows.append((first[tok], tok, "REFLOG-ONLY" if full in refl else "DANGLING", tok in a6))
print("cited juniper-ml commits reachable from no ref:", len(rows))
for r in sorted(rows):
    print(f"  ledger:{r[0]:<6d} {r[1]}  {r[2]:11s} in A6: {'yes' if r[3] else 'no'}")
