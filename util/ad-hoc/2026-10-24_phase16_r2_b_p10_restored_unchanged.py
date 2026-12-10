#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2B (adversarial on round 1's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p10_restored_unchanged.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: typ -> _typ.
"""Lane 16P-R2B probe 10: does the PR land the 2026-10-10 work "unchanged, with two recorded exceptions"?

For every path the 2026-10-10 work changed (git diff --name-only 2a69b817 1c38266a), compares its blob at 1c38266a with
its blob at 486e05ba (from ls-tree -r of each). Lists every path that differs or is absent at 486e05ba, grouped.
"""
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def tree(name):
    out = {}
    for line in (HERE / name).read_text().splitlines():
        meta, path = line.split("\t", 1)
        mode, _typ, blob = meta.split()
        out[path] = (mode, blob)
    return out


t1, t4 = tree("lstree_1c38.txt"), tree("lstree_486.txt")
paths = [p for p in (HERE / "restored_candidates.txt").read_text().splitlines() if p]
groups = defaultdict(list)
for p in paths:
    a, b = t1.get(p), t4.get(p)
    if a is None:
        groups["absent at 1c38266a (deleted by the 10-10 work)"].append(p)
    elif b is None:
        groups["absent at 486e05ba"].append(p)
    elif a == b:
        groups["identical"].append(p)
    else:
        groups["differs"].append(p)
for k, v in groups.items():
    print(f"{len(v):4d} {k}")
diff = groups.get("differs", [])
kinds = defaultdict(list)
for p in diff:
    if "/2026-10-10_phase12_r" in p:
        kinds["2026-10-10 lane probes"].append(p)
    else:
        kinds["other"].append(p)
for k, v in kinds.items():
    print(f"  differs, {k}: {len(v)}")
    if k == "other":
        for p in v:
            print("     ", p)
for p in groups.get("absent at 486e05ba", []):
    print("   absent:", p)
