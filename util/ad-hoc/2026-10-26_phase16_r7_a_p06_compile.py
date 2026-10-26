#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p06_compile.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: compile() every given file (no execution, no bytecode written).

usage: p06_compile.py FILE [FILE ...]
"""

import sys


def main():
    bad = 0
    for p in sys.argv[1:]:
        with open(p, encoding="utf-8") as fh:
            src = fh.read()
        try:
            compile(src, p, "exec")
        except SyntaxError as e:
            bad += 1
            print(f"FAIL {p}: {e}")
    print(f"compiled {len(sys.argv) - 1 - bad} of {len(sys.argv) - 1}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
