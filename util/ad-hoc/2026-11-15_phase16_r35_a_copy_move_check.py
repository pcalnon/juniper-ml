# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'copy_move_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: check that each copied form equals its round-34 source with only 'phase16-round34' -> 'phase16-round35'
and 'r34_' -> 'r35_' replaced (the copy tool's two moves), and print the counts of each move.
Usage: python3 -B copy_move_check.py <round-34 source> <copied form> [...pairs]
"""

import sys
from pathlib import Path

args = sys.argv[1:]
for src, cp in zip(args[0::2], args[1::2]):
    s = Path(src).read_text(encoding="utf-8")
    c = Path(cp).read_text(encoding="utf-8")
    n1, n2 = s.count("phase16-round34"), s.count("r34_")
    moved = s.replace("phase16-round34", "phase16-round35").replace("r34_", "r35_")
    print(f"{Path(cp).name}: equals source with the two moves: {moved == c} (phase16-round34: {n1}, r34_: {n2})")
    if moved != c:
        ml, cl = moved.splitlines(), c.splitlines()
        for i, (a, b) in enumerate(zip(ml, cl), 1):
            if a != b:
                print(f"  first difference at line {i}:\n    moved : {a[:160]!r}\n    copied: {b[:160]!r}")
                break
        if len(ml) != len(cl):
            print(f"  line counts differ: {len(ml)} vs {len(cl)}")
