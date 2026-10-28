#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_line_pin.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 4: map round 12's new stack and launcher citations from f694a450 to #2360's head 96c54b9f.

Uses difflib opcodes on the two extracted copies (isolated_stack_{f694a450,96c5}.bash and
verify_instance_{cc2,96c5}.bash; the launcher is unchanged between f694a450 and cc2bd0ba), and reports, for each
cited range, where each line lands at the head, or that it was rewritten.
"""

import difflib
from pathlib import Path

HERE = Path(__file__).resolve().parent


def mapping(a_path, b_path):
    a = (HERE / a_path).read_text().splitlines()
    b = (HERE / b_path).read_text().splitlines()
    m = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                m[i1 + k + 1] = j1 + k + 1
        else:
            for k in range(i1, i2):
                m[k + 1] = None
    return m, a, b


def show(name, m, cites):
    print(f"== {name}")
    for lo, hi in cites:
        got = [m.get(n) for n in range(lo, hi + 1)]
        if all(g is not None for g in got):
            contiguous = got == list(range(got[0], got[-1] + 1))
            offs = sorted({g - n for g, n in zip(got, range(lo, hi + 1))})
            print(f"  :{lo}-{hi} -> :{got[0]}-{got[-1]}  offsets {offs}  {'contiguous' if contiguous else 'NOT contiguous (lines inserted inside)'}")
        else:
            rew = [n for n, g in zip(range(lo, hi + 1), got) if g is None]
            kept = [(n, g) for n, g in zip(range(lo, hi + 1), got) if g is not None]
            print(f"  :{lo}-{hi} -> rewritten lines {rew}; kept {kept[:3]}...{kept[-2:] if kept else ''}")


stack_cites = [(79, 88), (103, 105), (115, 117), (231, 244), (361, 368), (380, 380), (412, 412), (522, 522), (538, 538),
               (556, 560), (572, 576), (596, 602), (607, 608), (623, 623), (86, 88), (116, 116), (599, 602), (608, 608), (531, 542)]
m, a, b = mapping("isolated_stack_f694a450.bash", "isolated_stack_96c5.bash")
show("util/isolated_stack.bash f694a450 -> 96c54b9f", m, stack_cites)
launch_cites = [(64, 64), (113, 113), (133, 155), (136, 154), (67, 70), (122, 127), (53, 53)]
m2, a2, b2 = mapping("verify_instance_cc2.bash", "verify_instance_96c5.bash")
show("launcher f694a450(=cc2bd0ba) -> 96c54b9f", m2, launch_cites)
