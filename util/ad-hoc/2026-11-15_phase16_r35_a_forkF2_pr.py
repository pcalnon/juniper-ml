# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/pr.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print a file's lines (optionally a range, optionally only lines matching a regex), masking email-shaped strings.

Usage: python3 -B pr.py <file> [first-last] [--grep REGEX] [--num]
"""
import re
import sys
from pathlib import Path

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def main():
    path = sys.argv[1]
    rng = None
    pat = None
    num = "--num" in sys.argv
    args = [a for a in sys.argv[2:] if a != "--num"]
    i = 0
    while i < len(args):
        if args[i] == "--grep":
            pat = re.compile(args[i + 1])
            i += 2
            continue
        rng = tuple(int(x) for x in args[i].split("-"))
        i += 1
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    a, b = (rng if rng else (1, len(lines)))
    for n in range(a, min(b, len(lines)) + 1):
        s = lines[n - 1]
        if pat and not pat.search(s):
            continue
        s = EMAIL.sub("<email>", s)
        print(f"{n}: {s}" if (num or pat or rng) else s)


if __name__ == "__main__":
    main()
