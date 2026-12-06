#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_stack_line_map.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p02: map util/isolated_stack.bash's lines at f694a450 to #2360's head 96c54b9f with difflib,
for the lines Phase 16 cites (round 14 added :105 and :213-224 to the line pin), and say whether each line's text is
unchanged. Reads gitobj/stack_{f694a450,96c54b9f}.bash (git show outputs). Writes nothing.
"""

import difflib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    a = (HERE / "gitobj" / "stack_f694a450.bash").read_text(encoding="utf-8").split("\n")
    b = (HERE / "gitobj" / "stack_96c54b9f.bash").read_text(encoding="utf-8").split("\n")
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    amap = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                amap[i1 + k + 1] = j1 + k + 1
    cites = [79, 80, 81, 82, 88, 105, 115, 116] + list(range(213, 225)) + list(range(231, 245)) + [355, 360, 361, 379, 411, 521, 538] + list(range(556, 561)) + list(range(572, 577)) + list(range(596, 603)) + list(range(604, 609))
    for n in cites:
        m = amap.get(n)
        print(f":{n} -> :{m}" + ("" if m else "  (changed or deleted)") + (f"  delta {m - n:+d}" if m else ""))
    # Ranges as the pin states them.
    for lo, hi in ((105, 105), (213, 224), (231, 244)):
        ms = [amap.get(n) for n in range(lo, hi + 1)]
        ok = all(ms) and ms == list(range(ms[0], ms[0] + len(ms)))
        print(f"range :{lo}-{hi} -> " + (f":{ms[0]}-{ms[-1]} contiguous, text unchanged" if ok else f"NOT contiguous: {ms}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
