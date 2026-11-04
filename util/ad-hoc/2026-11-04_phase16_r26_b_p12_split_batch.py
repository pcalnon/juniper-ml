#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p12_split_batch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p12: split a `git cat-file --batch` output into files named by the spec list's paths.

Usage: p12_split_batch.py <specs.txt> <batch.bin> <outdir>  (each spec line is `<rev>:<path>`; the file is written to
<outdir>/<basename of path>)."""
import sys
from pathlib import Path


def main(argv):
    specs = [ln.strip() for ln in Path(argv[1]).read_text(encoding="utf-8").splitlines() if ln.strip()]
    data = Path(argv[2]).read_bytes()
    out = Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    pos = 0
    for spec in specs:
        nl = data.index(b"\n", pos)
        header = data[pos:nl].decode()
        parts = header.split()
        if len(parts) != 3:
            raise SystemExit(f"bad header for {spec}: {header}")
        size = int(parts[2])
        body = data[nl + 1: nl + 1 + size]
        pos = nl + 1 + size + 1
        name = spec.split(":", 1)[1].rsplit("/", 1)[-1]
        (out / name).write_bytes(body)
    print(f"wrote {len(specs)} files to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
