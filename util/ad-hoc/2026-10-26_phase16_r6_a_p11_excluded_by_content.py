#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p11_excluded_by_content.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 11: split an archiver run's EXCLUDED files into listing-recognised copies and the rest.

Usage: p11_excluded_by_content.py <archiver-output.txt> a=<lane-a-dir> b=<lane-b-dir> -- <listing> [<listing> ...]
Prints the recognised count per lane and each unrecognised file with its blob id and size.
"""
import hashlib
import sys
from collections import Counter
from pathlib import Path


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main() -> int:
    argv = sys.argv[1:]
    cut = argv.index("--")
    out_txt = Path(argv[0])
    lanes = dict(a.split("=", 1) for a in argv[1:cut])
    known = set()
    for p in argv[cut + 1:]:
        for ln in Path(p).read_text(encoding="utf-8").splitlines():
            if ln.strip():
                known.add(ln.split(" ", 1)[0])
    rec = Counter()
    unrec = []
    total = 0
    for ln in out_txt.read_text(encoding="utf-8").splitlines():
        if not ln.startswith("EXCLUDED"):
            continue
        rest = ln[len("EXCLUDED"):].strip()
        name, rel = rest.split(": ", 1)
        data = (Path(lanes[name]) / rel).read_bytes()
        total += 1
        b = blob_id(data)
        if b in known:
            rec[name] += 1
        else:
            unrec.append((name, rel, b, len(data)))
    print(f"excluded={total} recognised={sum(rec.values())} ({dict(rec)}) unrecognised={len(unrec)}")
    for name, rel, b, n in unrec:
        print(f"  UNRECOGNISED {name}: {rel} blob={b} bytes={n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
