#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_line_pin_vs_head.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 08: the ledger's line pin ("Who, and from what") against #2360's current head 96c54b9f.

For each of the three files, map every f694a450 line to its 96c54b9f line with difflib (equal blocks only; a line in
a replaced block is "rewritten"), then check each move the pin states, and print the offset of every line the
artifact cites (collected from the freeze's texts by pattern: `util/<file>:<n>` and the bare `:<n>` that follow it in
the same parenthesis are not attempted; the cited set is given explicitly below from the pin and item 29).
"""

import difflib
import sys
from pathlib import Path

D = Path(sys.argv[1])
PAIRS = {
    "reaper": (D / "freeze" / "reaper.bash.txt", D / "gh" / "reaper_96c54b9f.bash.txt"),
    "stack": (D / "freeze" / "isolated_stack.bash.txt", D / "gh" / "stack_96c54b9f.bash.txt"),
    "launcher": (D / "freeze" / "launcher.bash.txt", D / "gh" / "launcher_96c54b9f.bash.txt"),
}
STATED = {
    "reaper": [(88, 110), (103, 130), (113, "rewritten"), (114, 141), (115, 142), (116, 143), (117, 144), (161, 196),
               (89, "rewritten")],
    "stack": [(86, 93), (87, 94), (88, 95), (116, 130), (379, 395), (521, 537), (556, 572), (560, 576), (572, 588),
              (576, 592), (599, 615), (602, 618), (608, 624), (115, "rewritten")],
    "launcher": [(53, "rewritten")] + [(n, n + 12) for n in (58, 64, 67, 70, 77, 78, 92, 96, 97, 108, 109, 113, 114,
                                                               122, 127, 136, 154)],
}
CITED = {
    "reaper": [88, 89, 103, 113, 114, 115, 116, 117, 161],
    "stack": [86, 87, 88, 115, 116, 355, 356, 357, 358, 359, 360, 361, 362, 363, 368, 378, 379, 380, 412, 521, 522, 556,
              557, 558, 559, 560, 572, 573, 574, 575, 576, 599, 600, 601, 602, 604, 605, 606, 607, 608],
}


def line_map(a, b):
    m = {}
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                m[i1 + k + 1] = j1 + k + 1
    return m


for name, (old_p, new_p) in PAIRS.items():
    old = old_p.read_text(encoding="utf-8").splitlines()
    new = new_p.read_text(encoding="utf-8").splitlines()
    m = line_map(old, new)
    print(f"== {name}: {len(old)} -> {len(new)} lines")
    bad = 0
    for o, want in STATED[name]:
        got = m.get(o, "rewritten")
        ok = got == want
        bad += not ok
        print(f"  stated :{o} -> {want}; measured {got}; {'OK' if ok else 'MISMATCH'}")
    print(f"  stated moves wrong: {bad}")
    for o in CITED.get(name, []):
        got = m.get(o, "rewritten")
        off = (got - o) if isinstance(got, int) else got
        print(f"    cited :{o} -> {got} ({off})")
