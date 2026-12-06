#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q19_codeql_diffs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: compare the CodeQL fixer's pre-fix copies with the archived files of the
freeze (extracted beforehand into a directory), printing for each changed file its unified diff's
changed lines only (no context).
Usage: q19_codeql_diffs.py <pre_codeql dir> <archived extract dir>
"""
import difflib
import sys
from pathlib import Path


def main():
    pre = Path(sys.argv[1])
    arch = Path(sys.argv[2])
    n = 0
    for p in sorted(pre.glob("*.py")):
        a = p.read_text(encoding="utf-8").splitlines()
        q = arch / p.name
        if not q.is_file():
            print(f"MISSING archived {p.name}")
            continue
        b = q.read_text(encoding="utf-8").splitlines()
        if a == b:
            continue
        n += 1
        print(f"== {p.name}")
        for line in difflib.unified_diff(a, b, lineterm="", n=0):
            if line.startswith(("---", "+++", "@@")):
                continue
            print("   " + line[:160])
    print(f"changed: {n} of {len(list(pre.glob('*.py')))}")


if __name__ == "__main__":
    main()
