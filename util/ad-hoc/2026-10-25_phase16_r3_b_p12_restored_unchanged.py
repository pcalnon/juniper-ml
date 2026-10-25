#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p12_restored_unchanged.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: the 2026-10-10 work as landed at 5b6fdb57 against its own record at 1c38266a.

The 2026-10-10 paths are those the 10-10 session changed relative to its base 2a69b817 (present at 1c38266a and
differing from 2a69b817, or absent there). For each, compare its blob at 1c38266a with 5b6fdb57's.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"


def load(name):
    d = {}
    for ln in (OUT / name).read_text().splitlines():
        sha, path = ln.split(" ", 1)
        d[path] = sha
    return d


t1c, t5b, t2a, tf6 = load("lstree_1c38.txt"), load("lstree_5b6f.txt"), load("lstree_2a69.txt"), load("lstree_f694.txt")
session = sorted(p for p in t1c if t2a.get(p) != t1c[p])
print("paths the 10-10 session changed (vs 2a69b817):", len(session))
same, differ, missing = [], [], []
for p in session:
    if p not in t5b:
        missing.append(p)
    elif t5b[p] == t1c[p]:
        same.append(p)
    else:
        differ.append(p)
print("identical at 5b6fdb57:", len(same), "differ:", len(differ), "absent at 5b6fdb57:", len(missing))
kinds = {}
for p in differ:
    if "2026-10-10_phase12_r" in p and p.endswith(".py"):
        k = "70-probe rewrite" if "phase12_r" in p else p
    else:
        k = p
    kinds.setdefault(k, []).append(p)
for k, v in sorted(kinds.items()):
    print(f"  {len(v):3d}  {k}" if len(v) > 1 else f"    1  {k}")
for p in missing:
    print("  absent:", p, "| at f694a450:", "yes" if p in tf6 else "no")
