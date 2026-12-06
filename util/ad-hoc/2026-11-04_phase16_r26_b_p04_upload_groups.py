#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_upload_groups.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p04: simulate the signed-push script's grouping (util/ad-hoc/2026-09-24_push_phase9_signed_groups.py
`pack`, max 250,000 raw bytes, the ledger alone last) over the branch's changed paths at 1956d8d9, from saved listings:
branch_paths.txt (git diff --name-only f694a450 1956d8d9) and lstree_1956.txt (git ls-tree -r -l 1956d8d9).
Prints the group count, total bytes, the biggest files and every group over 250,000 bytes."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"


def main():
    sizes = {}
    for ln in (D / "lstree_1956.txt").read_text(encoding="utf-8").splitlines():
        meta, path = ln.split("\t", 1)
        parts = meta.split()
        sizes[path] = int(parts[3])
    files = [ln.strip() for ln in (D / "branch_paths.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
    rest = sorted(f for f in files if f != LEDGER)
    groups, cur, size = [], [], 0
    for f in rest:
        n = sizes[f]
        if cur and size + n > 250_000:
            groups.append(cur)
            cur, size = [], 0
        cur.append(f)
        size += n
    if cur:
        groups.append(cur)
    if LEDGER in files:
        groups.append([LEDGER])
    total = sum(sizes[f] for f in files)
    print(f"files {len(files)}; total bytes {total:,}; groups {len(groups)}")
    big = sorted(files, key=lambda f: -sizes[f])[:8]
    for f in big:
        print(f"  {sizes[f]:>10,} {f}")
    for i, g in enumerate(groups, 1):
        s = sum(sizes[f] for f in g)
        if s > 250_000:
            print(f"group {i}: {len(g)} files {s:,} bytes (base64 ~{s * 4 // 3:,})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
