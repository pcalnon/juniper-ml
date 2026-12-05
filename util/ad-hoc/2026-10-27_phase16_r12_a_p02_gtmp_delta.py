#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_gtmp_delta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p02: which files' G-TMP literal-line counts differ between 6a098df8 and 4dcd0cd7.

Imports p01's matcher (PATTERN/PRAGMA read by ast from #2360's checker) and compares per-file counts over each
freeze's in-scope branch paths. Prints only file names, counts and line numbers, and the matched lines of files new in
round 11 (repository text, no secrets).

Usage (from the lane directory): python3 p02_gtmp_delta.py
"""

import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p01_gtmp_figures as p01  # noqa: E402


def counts(short):
    rows = [ln.rstrip("\n").split("\t") for ln in (HERE / f"names_{short}.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
    paths = {r[-1] for r in rows}
    scope = [p for p in paths if p01.in_scope(p)]
    with tarfile.open(HERE / "tars" / f"adhoc_{short}.tar") as tf:
        blobs = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile() and m.name in paths}
    return {p: p01.literal_lines(blobs[p]) for p in scope if p01.literal_lines(blobs[p])}


def main():
    a = counts("6a09")
    b = counts("4dcd")
    for p in sorted(set(a) | set(b)):
        if len(a.get(p, [])) != len(b.get(p, [])):
            print(f"{p}: {len(a.get(p, []))} -> {len(b.get(p, []))} lines {[n for n, _ in b.get(p, [])]}")
            if p not in a and "corrections" not in p:
                for n, t in b[p]:
                    print(f"    :{n}: {t[:160]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
