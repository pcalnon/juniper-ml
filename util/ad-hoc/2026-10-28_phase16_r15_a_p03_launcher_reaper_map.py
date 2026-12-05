#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_launcher_reaper_map.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p03: map the leg launcher's and the reaper's cited lines at f694a450 to #2360's head 96c54b9f
with difflib (the line pin says launcher ":53 rewritten; every later line +12" and reaper ":103 -> :130"), and print
the reaper's *.pid read at f694a450. Reads gitobj/{launcher,reaper}_{f694a450,96c54b9f}.bash. Writes nothing.
"""

import difflib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def amap(a, b):
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    out = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                out[i1 + k + 1] = j1 + k + 1
    return out


def main():
    la = (HERE / "gitobj" / "launcher_f694a450.bash").read_text(encoding="utf-8").split("\n")
    lb = (HERE / "gitobj" / "launcher_96c54b9f.bash").read_text(encoding="utf-8").split("\n")
    m = amap(la, lb)
    bad = [n for n in range(54, len(la) + 1) if m.get(n) != n + 12 and la[n - 1].strip()]
    print("launcher: lines after :53 not at +12 (non-blank):", bad[:20], "of", len(la) - 53)
    for n in (53, 64, 92, 96, 110, 113, 114, 115, 143, 154):
        print(f"  launcher :{n} -> :{m.get(n)}")
    ra = (HERE / "gitobj" / "reaper_f694a450.bash").read_text(encoding="utf-8").split("\n")
    rb = (HERE / "gitobj" / "reaper_96c54b9f.bash").read_text(encoding="utf-8").split("\n")
    rm = amap(ra, rb)
    for n in (88, 89, 93, 103, 104, 113, 161):
        print(f"  reaper :{n} -> :{rm.get(n)}   {ra[n - 1].strip()[:110]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
