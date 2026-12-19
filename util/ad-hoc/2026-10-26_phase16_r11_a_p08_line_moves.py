#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_line_moves.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 08: where juniper-ml#2360 (head 8563b535) puts each line of the reaper, the stack and the leg
launcher that Phase 16 cites at f694a450 (= 6a098df8's copies, which this branch leaves unchanged).

Maps old -> new lines with difflib over whole lines; a line inside a replace or delete block is REWRITTEN. Prints the
pin's seven claims, then every cited range with its new position and whether any line in it is rewritten.
"""

import difflib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "reaper": ("reaper_6a.bash", "dl2360/reap_pytest_orphans.bash.txt"),
    "stack": ("stack_6a.bash", "dl2360/isolated_stack.bash.txt"),
    "launcher": ("launcher_6a.bash", "dl2360/canopy_verify_instance.bash.txt"),
}
CITED = {
    "reaper": ["88", "89", "88-89", "110-117", "113-117", "161"],
    "stack": ["86-88", "115", "368", "378", "379", "380", "412", "521", "522", "556-560", "557-576", "567-570", "572-576", "599-602", "604-607", "608"],
    "launcher": ["53", "58", "64", "67-70", "77-78", "78", "92-96", "92-97", "97", "108-109", "113", "114", "122-127", "136-154"],
}
PIN = [("reaper", "88", "110"), ("reaper", "161", "196"), ("reaper", "89", "rewritten"), ("stack", "557-576", "573-592"), ("stack", "599-602", "615-618"), ("stack", "608", "624"), ("stack", "115", "rewritten")]


def mapping(old, new):
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    m = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        for k in range(i1, i2):
            m[k + 1] = (j1 + (k - i1) + 1) if tag == "equal" else None
    return m, sm.get_opcodes()


def rng(s):
    a, _, b = s.partition("-")
    return list(range(int(a), int(b or a) + 1))


def describe(m, s):
    lines = rng(s)
    news = [m.get(n) for n in lines]
    rewritten = [n for n, v in zip(lines, news) if v is None]
    moved = [v for v in news if v is not None]
    if not moved:
        return f"all rewritten {rewritten}"
    span = f"{min(moved)}-{max(moved)}" if len(moved) > 1 else f"{moved[0]}"
    shift = sorted(set(v - n for n, v in zip(lines, news) if v is not None))
    return f"-> :{span} (shift {shift})" + (f"; rewritten {rewritten}" if rewritten else "")


def main():
    maps = {}
    for key, (a, b) in FILES.items():
        old = (HERE / a).read_text(encoding="utf-8").split("\n")
        new = (HERE / b).read_text(encoding="utf-8").split("\n")
        m, ops = mapping(old, new)
        maps[key] = m
        print(f"== {key}: old {len(old)} lines, new {len(new)} lines; non-equal opcodes:")
        for tag, i1, i2, j1, j2 in ops:
            if tag != "equal":
                print(f"   {tag:8s} old {i1 + 1}-{i2} -> new {j1 + 1}-{j2}")
    print("\n== the pin's claims")
    for key, s, claim in PIN:
        print(f"   {key} :{s} claimed {claim}: {describe(maps[key], s)}")
    print("\n== every cited range")
    for key, cites in CITED.items():
        for s in cites:
            print(f"   {key:8s} :{s:8s} {describe(maps[key], s)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
