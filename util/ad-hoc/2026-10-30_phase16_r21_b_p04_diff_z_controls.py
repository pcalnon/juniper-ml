# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21B (adversarial on round 20's changes: the trio's stop as recorded, O13 and the owner's menu, the service legs without a backend and the drivers' canopy and log, the f039 bar, option 3, #2360 since juniper-ml#2391, the primaries' pulls, the records, the banners and the G5 account) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_diff_z_controls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21B probe p04: what `diff -q -Z` (this host's GNU diff) counts as a difference, by known-answer pairs.

Writes small control files under this lane's ctl/ directory (never /tmp) and prints each pair's exit status under
`diff -q -Z` and `diff -q -b`. Prints no file content beyond the literals defined here.
"""
import subprocess  # nosec B404 - runs diff with fixed argv on files this script writes
import sys
from pathlib import Path

CTL = Path(__file__).resolve().parent / "ctl" / "p04"

PAIRS = [
    ("final newline only", "line one\nline two\n", "line one\nline two"),
    ("trailing spaces, line 1 of 2", "a  \nb\n", "a\nb\n"),
    ("trailing spaces, line 2 of 2", "a\nb  \n", "a\nb\n"),
    ("trailing spaces, line 2 of 3", "a\nb  \nc\n", "a\nb\nc\n"),
    ("trailing spaces, longer line 2 of 3", "aaaa\nbbbb  \ncccc\n", "aaaa\nbbbb\ncccc\n"),
    ("trailing tab, line 3 of 3", "a\nb\nc\t\n", "a\nb\nc\n"),
    ("one trailing space, line 2 of 2", "a\nb \n", "a\nb\n"),
    ("round 20 lane B's a/b pair", "line one\nline two  \n", "line one\nline two"),
]


def run(flag, x, y):
    return subprocess.run(["diff", "-q", flag, str(x), str(y)], capture_output=True, check=False).returncode  # nosec B603 B607


def main():
    CTL.mkdir(parents=True, exist_ok=True)
    print(subprocess.run(["diff", "--version"], capture_output=True, text=True, check=False).stdout.splitlines()[0])  # nosec B603 B607
    for i, (name, a, b) in enumerate(PAIRS):
        pa, pb = CTL / f"{i}_a.txt", CTL / f"{i}_b.txt"
        pa.write_text(a, encoding="utf-8")
        pb.write_text(b, encoding="utf-8")
        print(f"{name!r}: -Z exit {run('-Z', pa, pb)}, -b exit {run('-b', pa, pb)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
