#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p15_reflog_dump.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 15: dump given reflog files' entries (old, new, UTC time, message), identity stripped.

Usage: p15_reflog_dump.py <reflog-file> [<reflog-file> ...]
"""
import datetime as dt
import re
import sys
from pathlib import Path

LINE = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")


def main() -> int:
    for f in sys.argv[1:]:
        print(f"== {Path(f).name} ({f.split('/.git/')[-1]})")
        for ln in Path(f).read_text(encoding="utf-8", errors="replace").splitlines():
            m = LINE.match(ln)
            if not m:
                continue
            old, new, ts, _tz, msg = m.groups()
            t = dt.datetime.fromtimestamp(int(ts), tz=dt.timezone.utc)
            print(f"  {old[:8]} -> {new[:8]} {t:%Y-%m-%d %H:%M:%SZ} {msg[:80]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
