# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f7/short_new.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Short lines (at the rule width) present in a file's new version whose (line text, next line's first unit) pair is
absent from its old version: so a seam that round 29 made, even on an unchanged line, shows.

Usage: python3 -I short_new.py <old file> <new file>
"""

import subprocess  # nosec B404 - fixed argv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def flagged(path):
    r = subprocess.run([sys.executable, "-I", str(HERE / "short_mine.py"), path], capture_output=True, text=True, check=False)  # nosec B603
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    out = {}
    for ln in r.stdout.splitlines():
        if ln.startswith(("SHORT ", "SPLIT")):
            n = int(ln.split(":")[1].split()[0])
            key = (ln.split()[0], lines[n - 1], lines[n] if n < len(lines) else "")
            out[key] = (n, ln)
    return out


def main():
    old, new = flagged(sys.argv[1]), flagged(sys.argv[2])
    fresh = [v for k, v in new.items() if k not in old]
    for n, ln in sorted(fresh):
        print(ln)
    print(f"{len(fresh)} new at the rule width (old {len(old)}, new {len(new)})")


if __name__ == "__main__":
    main()
