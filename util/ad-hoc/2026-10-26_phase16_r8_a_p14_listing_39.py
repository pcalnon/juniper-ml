#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_listing_39.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 14: map each of round 7's 39 changed paths to this lane's scratch copy of its 33d3605e blob,
check each copy's blob id against the 33d3605e listing, and write the copies' paths, one per line, for the scanner.

usage: p14_listing_39.py <diff --name-only file> <ls-tree 33d3605e> <out listing>
"""

import hashlib
import sys
from pathlib import Path

ME = Path(__file__).resolve().parent


def where(path):
    name = Path(path).name
    if path.startswith("util/ad-hoc/2026-10-26_phase16_r7_"):
        return ME / "frozen_probes" / name
    if path.startswith("util/ad-hoc/2026-10-26_phase16_orchestrator_"):
        return ME / "ext_33d" / name
    if path == "util/ad-hoc/2026-10-26_phase16_ledger_round7_corrections.py":
        return ME / "pass_r7.py"
    return ME / "after" / path


def main():
    tree = {}
    for line in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
        meta, name = line.split("\t", 1)
        tree[name] = meta.split()[2]
    paths = [p for p in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if p]
    ok = 0
    out = []
    for p in paths:
        f = where(p)
        data = f.read_bytes()
        bid = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        if bid == tree.get(p):
            ok += 1
        else:
            print("MISMATCH", p)
        out.append(str(f))
    Path(sys.argv[3]).write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(paths)} paths; {ok} copies equal their 33d3605e blobs")


if __name__ == "__main__":
    sys.exit(main())
