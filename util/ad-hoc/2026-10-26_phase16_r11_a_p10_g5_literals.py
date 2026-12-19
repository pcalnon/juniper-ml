#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_g5_literals.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 10: the home-directory literals the G5 rewrite replaced in rounds 8's and 9's lane-b probes.

Reads the probes from ``tars/scope_6a098df8.tar`` and finds each line in the rewrite tool's reversed forms
(``str(Path.home()) + "/..."`` and ``Path.home() / "..."``), printing the literal it restores with the home directory
shown as ``~``, and every comment line that mentions a hand edit, G5 or the rewrite (the hand-edited probe's marker).
"""

import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV_STR = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*str\(Path\.home\(\)\) \+ "/([^"\\]*)"')
REV_PATH = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*Path\.home\(\) / "([^"\\]*)"')
PROBE = re.compile(r"^util/ad-hoc/2026-10-26_phase16_r(8|9)_b_(p\d\d)_.*\.py$")
MARK = re.compile(r"^#.*(?:G5|hand|by hand|home_path_literal_rewrite|Path\.home)", re.I)


def main():
    with tarfile.open(HERE / "tars" / "scope_6a098df8.tar") as tf:
        files = {m.name: tf.extractfile(m).read().decode("utf-8") for m in tf.getmembers() if m.isfile() and PROBE.match(m.name)}
    for name in sorted(files):
        rnd, p = PROBE.match(name).groups()
        lines = files[name].splitlines()
        assigns = []
        other_home = []
        for i, ln in enumerate(lines, 1):
            m = REV_STR.match(ln) or REV_PATH.match(ln)
            if m:
                assigns.append((i, m.group(1), "~/" + m.group(2)))
            elif "Path.home()" in ln:
                other_home.append((i, ln.strip()[:150]))
        marks = [(i, ln[:200]) for i, ln in enumerate(lines[:40], 1) if MARK.match(ln)]
        print(f"== round {rnd} b {p}: {name.rsplit('/', 1)[-1]}")
        for a in assigns:
            print(f"   assign :{a[0]} {a[1]} = {a[2]}")
        for o in other_home:
            print(f"   other Path.home() :{o[0]} {o[1]}")
        for mk in marks:
            print(f"   marker :{mk[0]} {mk[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
