#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p05_unbatch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: split a `git cat-file --batch` output into files named by the spec's basename.

usage: p05_unbatch.py <specs.txt> <batch.bin> <outdir>
"""

import sys
from pathlib import Path


def main():
    specs = [s for s in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if s.strip()]
    data = Path(sys.argv[2]).read_bytes()
    out = Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    pos = 0
    n = 0
    for spec in specs:
        nl = data.index(b"\n", pos)
        head = data[pos:nl].decode()
        pos = nl + 1
        parts = head.split()
        if len(parts) != 3 or parts[1] != "blob":
            print("BAD", spec, head)
            return 1
        size = int(parts[2])
        body = data[pos:pos + size]
        pos += size + 1  # trailing LF
        name = spec.split(":", 1)[1].rsplit("/", 1)[1]
        (out / name).write_bytes(body)
        n += 1
    print(f"wrote {n} files to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
