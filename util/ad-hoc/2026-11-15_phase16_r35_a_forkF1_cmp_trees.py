#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/cmp_trees.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare files under two roots byte for byte: cmp_trees.py <rootA> <rootB> [relpath ...].

With no relpaths, compares every file under rootA. Prints, per file, its sha256 under each root (12 hex) and
whether the bytes are equal; for an unequal pair, the first differing line number. Prints no file content.
"""
import hashlib
import sys
from pathlib import Path


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def main():
    a, b = Path(sys.argv[1]), Path(sys.argv[2])
    rels = sys.argv[3:]
    if not rels:
        rels = sorted(str(p.relative_to(a)) for p in a.rglob("*") if p.is_file())
    neq = 0
    for r in rels:
        pa, pb = a / r, b / r
        if not pa.exists() or not pb.exists():
            print(f"MISSING {r}: A={pa.exists()} B={pb.exists()}")
            neq += 1
            continue
        ba, bb = pa.read_bytes(), pb.read_bytes()
        if ba == bb:
            print(f"EQUAL   {sha(pa)} {len(ba):>9} {r}")
        else:
            neq += 1
            la, lb = ba.split(b"\n"), bb.split(b"\n")
            first = next((i + 1 for i, (x, y) in enumerate(zip(la, lb)) if x != y), min(len(la), len(lb)) + 1)
            print(f"DIFFER  {sha(pa)} {sha(pb)} {len(ba)} {len(bb)} first-diff-line {first} {r}")
    print(f"{len(rels)} files, {neq} unequal")
    return 1 if neq else 0


if __name__ == "__main__":
    sys.exit(main())
