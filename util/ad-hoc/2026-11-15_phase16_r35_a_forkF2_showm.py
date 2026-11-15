# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/showm.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""show.py with email-shaped strings masked and an optional cut: python3 -B showm.py <file> [--cut N] a-b [a-b ...]"""
import re
import sys
from pathlib import Path

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
args = sys.argv[1:]
path = args.pop(0)
cut = 10**6
if args and args[0] == "--cut":
    cut = int(args[1])
    args = args[2:]
lines = Path(path).read_text(encoding="utf-8").split("\n")
for spec in args:
    a, b = (int(x) for x in spec.split("-"))
    for n in range(a, min(b, len(lines)) + 1):
        s = lines[n - 1]
        ind = len(s) - len(s.lstrip(" "))
        body = EMAIL.sub("<email>", s.lstrip(" "))
        print(f"{n:6d} [{ind:2d}] ({len(s):3d}) {body[:cut]}")
    print("------")
