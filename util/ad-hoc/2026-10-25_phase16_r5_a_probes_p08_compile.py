#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5A (replay and re-derivation of round 4's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p08_compile.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compile each archived Phase 16 lane probe in memory (no .pyc written) and report failures.

Usage: p08_compile.py ADHOC_DIR
"""
import re
import sys
from pathlib import Path

PAT = re.compile(r"^2026-10-2[45]_phase16_r([1-4])_.*\.py$")


def main():
    d = Path(sys.argv[1])
    per = {}
    bad = []
    for f in sorted(d.iterdir()):
        m = PAT.match(f.name)
        if not m:
            continue
        per[m.group(1)] = per.get(m.group(1), 0) + 1
        try:
            compile(f.read_text(encoding="utf-8"), str(f), "exec")
        except SyntaxError as e:
            bad.append((f.name, f"{e.__class__.__name__}: {e}"))
    print("per round:", dict(sorted(per.items())), "total", sum(per.values()))
    print("compile failures:", len(bad))
    for n, e in bad:
        print("  ", n, e)


if __name__ == "__main__":
    main()
