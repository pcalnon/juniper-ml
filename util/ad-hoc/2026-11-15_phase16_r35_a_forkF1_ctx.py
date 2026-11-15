#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/ctx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Find a literal phrase in files and print each hit's file, line and N characters of context either side.

Usage: ctx.py <phrase> <N> <file-or-dir> [...]   (directories are walked fully, ignore files NOT honoured)
Masks email shapes. Newlines in the context are shown as ' / '.
"""
import os
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def files(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, _d, fs in os.walk(p):
                for f in sorted(fs):
                    yield os.path.join(root, f)
        else:
            yield p


def main():
    phrase, n = sys.argv[1], int(sys.argv[2])
    hits = 0
    for f in files(sys.argv[3:]):
        try:
            t = _p16_read(f, encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        start = 0
        while True:
            i = t.find(phrase, start)
            if i < 0:
                break
            hits += 1
            line = t.count("\n", 0, i) + 1
            c = t[max(0, i - n) : i + len(phrase) + n].replace("\n", " / ")
            print(f"{f}:{line}: …{EMAIL.sub('<email>', c)}…")
            start = i + 1
    print(f"({hits} hits)")


if __name__ == "__main__":
    main()
