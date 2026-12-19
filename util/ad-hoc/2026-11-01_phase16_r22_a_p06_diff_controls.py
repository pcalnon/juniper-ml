# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_diff_controls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 06: run ``diff -q -Z`` and ``diff -q -b`` on known-answer pairs in both orders, printing only
exit codes (files are this lane's own controls in ``dz/``).

Usage: python3 p06_diff_controls.py <dz dir>
"""

import subprocess  # nosec B404 - fixed argv, the host's diff
import sys
from pathlib import Path

PAIRS = [
    ("base.txt", "nofinal.txt", "final newline missing in the second"),
    ("base.txt", "sp1.txt", "one trailing space on line 1 of the second"),
    ("base.txt", "sp2.txt", "two trailing spaces on line 1 of the second"),
    ("base.txt", "sp3.txt", "three trailing spaces on line 1 of the second"),
    ("base.txt", "sp2last.txt", "two trailing spaces on the last line of the second"),
    ("base.txt", "tab1.txt", "a trailing tab on line 1 of the second"),
    ("base.txt", "sp2nofinal.txt", "two trailing spaces and no final newline in the second"),
]


def code(flag, a, b, d):
    r = subprocess.run(["diff", "-q", flag, str(d / a), str(d / b)], capture_output=True, text=True, check=False)  # nosec B603 B607
    return r.returncode


def main():
    d = Path(sys.argv[1])
    print(f"{'pair':58s} -Z(a,b) -Z(b,a) -b(a,b) -b(b,a)")
    for a, b, what in PAIRS:
        print(f"{what:58s} {code('-Z', a, b, d):7d} {code('-Z', b, a, d):7d} {code('-b', a, b, d):7d} {code('-b', b, a, d):7d}")


if __name__ == "__main__":
    main()
