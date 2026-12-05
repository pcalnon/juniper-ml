#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'show_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A helper: print numbered lines of a file. Usage: show_lines.py FILE SPEC [SPEC ...] [--cut N]

SPEC is ``N`` or ``A-B``. Lines are printed as ``NNNN| text``, cut to --cut characters (default 200).
"""

import sys
from pathlib import Path


def main(argv):
    cut = 200
    if "--cut" in argv:
        i = argv.index("--cut")
        cut = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2 :]
    path, specs = argv[0], argv[1:]
    lines = Path(path).read_text(encoding="utf-8", errors="replace").split("\n")
    for spec in specs:
        a, _, b = spec.partition("-")
        a = int(a)
        b = int(b) if b else a
        for n in range(a, b + 1):
            if 1 <= n <= len(lines):
                print(f"{n:5d}| {lines[n - 1][:cut]}")
        print("-----")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
