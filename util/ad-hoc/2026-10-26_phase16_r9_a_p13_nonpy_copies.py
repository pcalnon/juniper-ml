#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_nonpy_copies.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9A probe p13: which non-.py scripts in round 8's lane directories are copies the round-8 blob listings
recognise, and which are the lanes' own (so unarchived by the .py-only archiver).

Usage: p13_nonpy_copies.py R8_SCRATCH
"""
import hashlib
import sys
from pathlib import Path

EXTS = {".bash", ".sh", ".js", ".mjs", ".ts"}


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main(r8):
    r8 = Path(r8)
    known = set()
    for f in (r8 / "blobs").glob("*.txt"):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                known.add(line.split(" ", 1)[0])
    for d in ("lane16PR8A", "lane16PR8B"):
        for p in sorted((r8 / d).rglob("*")):
            if p.is_file() and p.suffix in EXTS and "__pycache__" not in p.parts:
                own = blob_id(p.read_bytes()) not in known
                print(f"{'OWN ' if own else 'copy'} {d}/{p.relative_to(r8 / d).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
