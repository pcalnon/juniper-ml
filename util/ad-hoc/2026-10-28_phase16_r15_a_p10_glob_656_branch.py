#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_glob_656_branch.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p10: globs over the branch's own .py paths at 216b4985 (branch_paths_216.txt) and over the
extraction ext216/util/ad-hoc/, looking for one that yields round 14's 656. Writes nothing.
"""

import fnmatch
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    branch = [p for p in (HERE / "branch_paths_216.txt").read_text(encoding="utf-8").splitlines() if p.endswith(".py")]
    tree = sorted("util/ad-hoc/" + f.name for f in (HERE / "ext216" / "util" / "ad-hoc").glob("*.py"))
    globs = [
        "util/ad-hoc/*_r*_*.py",
        "util/ad-hoc/2026-10-*_r*_*.py",
        "util/ad-hoc/2026-10-*_phase1*_r*_*.py",
        "util/ad-hoc/2026-10-*_phase1[26]_r*.py",
        "util/ad-hoc/2026-10-*_phase1[26]_*.py",
        "util/ad-hoc/2026-10-2*.py",
        "util/ad-hoc/2026-10-*.py",
    ]
    for g in globs:
        b = [p for p in branch if fnmatch.fnmatch(p, g)]
        t = [p for p in tree if fnmatch.fnmatch(p, g)]
        print(f"{g:42} branch {len(b):4}   tree {len(t):4}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
