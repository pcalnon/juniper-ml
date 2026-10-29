#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p10_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15B probe p10: print numbered lines of a file. Usage: p10_lines.py FILE SPEC [SPEC ...], SPEC = N or N-M."""

import sys
from pathlib import Path


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").splitlines()
    for spec in sys.argv[2:]:
        a, _, b = spec.partition("-")
        lo, hi = int(a), int(b or a)
        for n in range(lo, hi + 1):
            if 1 <= n <= len(lines):
                print(f"{n}: {lines[n - 1][:170]}")
        print("--")
    return 0


if __name__ == "__main__":
    sys.exit(main())
