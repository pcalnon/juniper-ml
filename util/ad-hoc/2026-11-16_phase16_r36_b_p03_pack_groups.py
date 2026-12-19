#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_pack_groups.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36B probe 03: reproduce util/ad-hoc/2026-09-24_push_phase9_signed_groups.py's pack() from blob sizes.

Inputs (written beforehand by git into this scratch): an ``ls-tree -r -l`` listing of the tree and a
``diff --name-status f694a450 <rev>`` listing of the branch's paths.  Prints the group count, the paths, the REST
budget 1 + 6G + 2P, the calls through the last group (1 + 6G + P), the REST call index at which each group's GraphQL
call is made (no retries), the ledger's size and base64 size, and the largest non-ledger group.
"""
import sys

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"


def main():
    lstree, names = sys.argv[1], sys.argv[2]
    max_bytes = int(sys.argv[3]) if len(sys.argv) > 3 else 250_000
    size = {}
    with open(lstree, encoding="utf-8") as fh:
        for line in fh:
            meta, path = line.rstrip("\n").split("\t", 1)
            parts = meta.split()
            size[path] = int(parts[3]) if parts[3] != "-" else 0
    files = []
    with open(names, encoding="utf-8") as fh:
        for line in fh:
            st, path = line.rstrip("\n").split("\t", 1)
            assert st in ("A", "M"), st
            files.append(path)
    rest = sorted(f for f in files if f != LEDGER)
    groups, cur, sz = [], [], 0
    for f in rest:
        n = size[f]
        if cur and sz + n > max_bytes:
            groups.append(cur)
            cur, sz = [], 0
        cur.append(f)
        sz += n
    if cur:
        groups.append(cur)
    if LEDGER in files:
        groups.append([LEDGER])
    G, P = len(groups), len(files)
    print(f"paths {P}, groups {G}, ledger last alone: {groups[-1] == [LEDGER]}")
    print(f"REST total 1 + 6G + 2P = {1 + 6 * G + 2 * P}; through the last group 1 + 6G + P = {1 + 6 * G + P}")
    # Call index of each group's GraphQL call: start(1), then per earlier group (2 pre + 2 + n read-back + 2 script),
    # then this group's 2 pre-calls.
    calls = 1
    land_at = []
    for g in groups:
        calls += 2
        land_at.append(calls)  # REST calls made before this group's createCommitOnBranch
        calls += 2 + len(g) + 2
    print(f"REST calls made before the last group's mutation: {land_at[-1]}; after its verification: {calls}")
    led = size.get(LEDGER, 0)
    print(f"ledger {led:,} bytes, base64 {-(-led // 3) * 4:,}")
    big = max(groups[:-1], key=lambda g: sum(size[f] for f in g))
    print(f"largest other group: {len(big)} files, {sum(size[f] for f in big):,} bytes")
    over = [f for f in rest if size[f] > max_bytes]
    print(f"non-ledger files over max_bytes: {len(over)} {over[:3]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
