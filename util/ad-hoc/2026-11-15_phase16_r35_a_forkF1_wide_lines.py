#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/wide_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Print every line wider than a width in each file, with its number, width and first 90 characters.

Usage: wide_lines.py <width> <file> [<file> ...]  (also prints each file's line count and widest line)
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    w = int(sys.argv[1])
    for p in sys.argv[2:]:
        lines = _p16_read(p, encoding="utf-8").split("\n")
        widest = max(range(len(lines)), key=lambda i: len(lines[i]))
        over = [(i + 1, len(l)) for i, l in enumerate(lines) if len(l) > w]
        print(f"{p.rsplit('/', 1)[-1]}: {len(lines)} pieces, widest {len(lines[widest])} at {widest + 1}, over {w}: {[n for n, _ in over]}")
        for n, L in over:
            print(f"   {n}: {L}: {lines[n - 1][:90]!r}")


if __name__ == "__main__":
    main()
