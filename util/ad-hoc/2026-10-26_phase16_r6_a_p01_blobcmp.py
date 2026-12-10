#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p01_blobcmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 01: compare files under a tree root with an `ls-tree` listing by git blob hash.

Usage: p01_blobcmp.py <lstree.txt> <tree-root> [<other-tree-root>]
Prints, per listed path, whether the file under <tree-root> hashes to the listed blob id, and (when a second
root is given) whether the two roots' files are byte-identical.
"""
import hashlib
import sys
from pathlib import Path


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def main() -> int:
    listing = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    root = Path(sys.argv[2])
    other = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    bad = 0
    for line in listing:
        meta, path = line.split("\t", 1)
        _mode, _typ, sha = meta.split()
        data = (root / path).read_bytes()
        ok = blob_id(data) == sha
        same = None
        if other is not None:
            same = (other / path).read_bytes() == data
        bad += (not ok) + (same is False)
        print(f"{'MATCH' if ok else 'DIFF '} blob={sha[:12]} bytes={len(data)} {path}" + ("" if same is None else f" identical_to_other={same}"))
    print(f"mismatches={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
