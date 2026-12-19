#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'cmp_trees.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare two trees' files byte for byte, for the seven files the round-2 pass touches.

Usage: cmp_trees.py <tree_a> <tree_b> [--hash-only]
Prints, per file, sha256 of each side and whether they are identical; with differences, a unified diff head.
"""
import difflib
import hashlib
import sys
from pathlib import Path

FILES = [
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_INDEX_consolidated-development-paths.md",
    "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/README.md",
]


def main():
    a, b = Path(sys.argv[1]), Path(sys.argv[2])
    hash_only = "--hash-only" in sys.argv
    allsame = True
    for f in FILES:
        da = (a / f).read_bytes()
        if hash_only:
            print(hashlib.sha256(da).hexdigest()[:16], len(da), f)
            continue
        db = (b / f).read_bytes()
        same = da == db
        allsame &= same
        print(("IDENTICAL" if same else "DIFFERENT"), hashlib.sha256(da).hexdigest()[:16], hashlib.sha256(db).hexdigest()[:16], len(da), len(db), f)
        if not same:
            ta = da.decode("utf-8").splitlines(keepends=True)
            tb = db.decode("utf-8").splitlines(keepends=True)
            for i, line in enumerate(difflib.unified_diff(ta, tb, "a/" + f, "b/" + f, n=1)):
                if i > 80:
                    print("...")
                    break
                sys.stdout.write(line)
    if not hash_only:
        print("ALL IDENTICAL" if allsame else "SOME DIFFER")


if __name__ == "__main__":
    main()
