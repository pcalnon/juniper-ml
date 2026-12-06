#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p13_compile.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 13: compile each given Python file with compile() (no .pyc written); report failures.

Usage: p13_compile.py FILE [FILE ...]
"""
import sys
from pathlib import Path


def main() -> int:
    bad = 0
    for f in sys.argv[1:]:
        try:
            compile(Path(f).read_text(encoding="utf-8"), f, "exec")
        except (SyntaxError, ValueError, UnicodeDecodeError) as exc:
            bad += 1
            print(f"FAIL {f}: {exc}")
    print(f"compiled={len(sys.argv) - 1} failures={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
