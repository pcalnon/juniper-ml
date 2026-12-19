#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_show_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9A probe p01: print numbered lines of a file.

Usage: p01_show_lines.py FILE SPEC [SPEC ...] [--width N]
SPEC is a line number or an inclusive range A-B. Prints "<label>:<n>: <text>" truncated to --width characters.
Read-only; reads only the file named.
"""
import sys
from pathlib import Path


def main(argv):
    width = 240
    args = list(argv)
    if "--width" in args:
        i = args.index("--width")
        width = int(args[i + 1])
        del args[i:i + 2]
    path = Path(args[0])
    label = path.name
    lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
    for spec in args[1:]:
        if "-" in spec:
            a, b = (int(x) for x in spec.split("-", 1))
        else:
            a = b = int(spec)
        for n in range(a, b + 1):
            text = lines[n - 1] if 0 < n <= len(lines) else "<past end>"
            print(f"{label}:{n}: {text[:width]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
