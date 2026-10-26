#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_blob_compare.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 01: compare a scratch tree's files with a commit's blobs, by git blob hash.

Usage: p01_blob_compare.py <ls-tree listing> <tree root> [<tree root> ...]
For every regular file under each root (skipping util/), compute its git blob id and compare it with the
listing's entry at the same repository path. Prints MATCH / DIFFER / ABSENT per file.
"""

import hashlib
import sys
from pathlib import Path


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def load_listing(path: str) -> dict:
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            meta, name = line.rstrip("\n").split("\t", 1)
            _mode, kind, sha = meta.split()
            if kind == "blob":
                out[name] = sha
    return out


def main() -> int:
    listing = load_listing(sys.argv[1])
    bad = 0
    for root in sys.argv[2:]:
        rp = Path(root)
        for f in sorted(rp.rglob("*")):
            if not f.is_file():
                continue
            rel = f.relative_to(rp).as_posix()
            if rel.startswith("util/"):
                continue
            mine = blob_id(f.read_bytes())
            theirs = listing.get(rel)
            if theirs is None:
                state = "ABSENT"
                bad += 1
            elif theirs == mine:
                state = "MATCH"
            else:
                state = "DIFFER"
                bad += 1
            print(f"{state:6} {mine[:12]} {(theirs or '-')[:12]} {rel}")
    print(f"non-matching: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
