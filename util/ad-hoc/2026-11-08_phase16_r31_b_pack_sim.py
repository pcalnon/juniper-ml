#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'pack_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Simulate the push script's pack() on the freeze's PR paths, with sizes from `git ls-tree -r -l 36f40700`.

Lane 16P-R31B probe. Inputs: tree_36f4_sizes.txt and pr_status_36f4.txt in this directory.
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
MAX = 250_000


def main():
    sizes = {}
    for ln in (HERE / "tree_36f4_sizes.txt").read_text(encoding="utf-8").splitlines():
        meta, _, path = ln.partition("\t")
        parts = meta.split()
        if parts[1] == "blob":
            sizes[path] = int(parts[3])
    status = [ln.split("\t") for ln in (HERE / "pr_status_36f4.txt").read_text(encoding="utf-8").splitlines() if ln]
    odd = [s for s in status if s[0] not in ("A", "M")]
    files = [s[1] for s in status]
    rest = sorted(f for f in files if f != LEDGER)
    groups, cur, size = [], [], 0
    for f in rest:
        n = sizes[f]
        if cur and size + n > MAX:
            groups.append(cur)
            cur, size = [], 0
        cur.append(f)
        size += n
    if cur:
        groups.append(cur)
    groups.append([LEDGER])
    gsz = [sum(sizes[f] for f in g) for g in groups]
    print(f"files {len(files)} (odd statuses {len(odd)}); groups {len(groups)}; max non-ledger group {max(gsz[:-1])} bytes; ledger {gsz[-1]} bytes")
    big = sorted(((sizes[f], f) for f in rest if sizes[f] > 200_000), reverse=True)[:5]
    print("largest non-ledger files:", big)
    print("total bytes:", sum(gsz))


if __name__ == "__main__":
    main()
