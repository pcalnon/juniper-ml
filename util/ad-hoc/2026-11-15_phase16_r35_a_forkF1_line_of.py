#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/line_of.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Print the line number(s) at which each phrase occurs in each file (phrases may not span lines).

Usage: line_of.py <file> [<file> ...] -- <phrase> [<phrase> ...]
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    i = sys.argv.index("--")
    files, phrases = sys.argv[1:i], sys.argv[i + 1:]
    for f in files:
        lines = _p16_read(f, encoding="utf-8").splitlines()
        for ph in phrases:
            hits = [n + 1 for n, l in enumerate(lines) if ph in l]
            print(f"{f.rsplit('/', 1)[-1]}: {ph!r}: {hits[:12]}")


if __name__ == "__main__":
    main()
