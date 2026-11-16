# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/g5_by_round.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: the 143 G5-marked files by round and lane (TOOL / HAND), from the same rule as g5_account.py.

Usage: python3 -B g5_by_round.py <git grep -l output (commit:path)> <tree root>
Writes nothing.
"""

import collections
import re
import sys
from pathlib import Path

TOOLNAME = "home_path_literal_rewrite.py"


def main():
    files = [ln.split(":", 1)[1] for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.strip()]
    root = Path(sys.argv[2])
    c = collections.Counter()
    for f in files:
        lines = (root / f).read_text(encoding="utf-8", errors="replace").split("\n")
        i = 1 if lines and lines[0].startswith("#!") else 0
        is_tool = len(lines) > i and lines[i].startswith("# Rewritten ") and "for gate G5" in lines[i] and TOOLNAME in lines[i]
        is_hand = any(ln.startswith("# Edited ") and "by hand for gate G5" in ln for ln in lines[:10])
        if not (is_tool or is_hand):
            continue
        m = re.search(r"_phase16_r(\d+)_([abo])_", f)
        key = (f"r{m.group(1)}", m.group(2)) if m else (f.split("/")[-1][:10], "-")
        c[(key, "HAND" if is_hand else "TOOL")] += 1
    rounds = collections.defaultdict(lambda: collections.Counter())
    for ((rnd, lane), kind), n in c.items():
        rounds[rnd][(lane, kind)] += n
    for rnd in sorted(rounds, key=lambda r: (not r.startswith("r"), int(r[1:]) if r.startswith("r") and r[1:].isdigit() else 0, r)):
        tot = sum(rounds[rnd].values())
        print(f"{rnd:12s} total {tot:3d}  {dict(sorted(rounds[rnd].items()))}")
    print("sum", sum(c.values()))


if __name__ == "__main__":
    main()
