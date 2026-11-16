# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'wait_returns.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A helper: wait (at most N seconds) until the forks' return files exist; print which exist.

Usage: python3 -B wait_returns.py <seconds> <file> [<file> ...]
Writes nothing.
"""

import sys
import time
from pathlib import Path


def main():
    limit = float(sys.argv[1])
    files = [Path(p) for p in sys.argv[2:]]
    start = time.monotonic()
    while time.monotonic() - start < limit:
        if all(f.is_file() and f.stat().st_size > 0 for f in files):
            break
        time.sleep(10)
    for f in files:
        print(f"{f.parent.name}/{f.name}: {'present, ' + str(f.stat().st_size) + ' bytes' if f.is_file() else 'absent'}")
    print(f"waited {time.monotonic() - start:.0f} s")


if __name__ == "__main__":
    main()
