# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_new_ranges.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each substitution of round 17's pass: its new text's line range in the frozen (8471c092) file, the width the
generator's rewrap actually used, and for each non-final line under 80% of the asked width, whether the next word
would have fitted on it (a break without cause) or not.

Usage: python3 p02_new_ranges.py <a2c5572e tree> <8471c092 tree> <spec> <pass.py> <gen.py>
"""

import importlib.util
import sys
from pathlib import Path

tree, ftree, spec, passpy, genpy = (Path(a) for a in sys.argv[1:6])


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m


gen = load("gen_r15_mod2", genpy)
pm = load("pass_r17_mod2", passpy)
consts = {k: getattr(pm, k) for k in ("LEDGER", "H_1025", "H_PARENT", "PR_DRAFT", "ARCHIVE_RUNS", "H_R14", "H_R15")}
ftexts = {k: (ftree / v).read_text(encoding="utf-8") for k, v in consts.items()}
blocks = gen.parse(spec)
for i, (blk, (path, old, new)) in enumerate(zip(blocks, pm.SUBS)):
    kind, const = blk["head"][0], blk["head"][1]
    ft = ftexts[const]
    n = ft.count(new)
    off = ft.index(new)
    s = ft[:off].count("\n") + 1
    e = s + new.count("\n")
    line = f"[{i:2d}] {kind:5s} {const:12s} new=lines {s}-{e} (occurs {n})"
    if kind == "WIN":
        first, rest, width = gen.prefix(blk["head"][4]), gen.prefix(blk["head"][5]), int(blk["head"][6])
        newl = new.split("\n")
        # which width reproduces new?
        parts = [newl[0][len(first):]] + [x[len(rest):] for x in newl[1:]]
        text = " ".join(p.strip() for p in parts)
        used = None
        for w in range(width, width - 11, -1):
            if "\n".join(gen.wrap(text, first, rest, w)) == new:
                used = w
                break
        line += f" asked width {width}, used {used}"
        print(line)
        for k, ln in enumerate(newl[:-1]):
            if len(ln) < 0.8 * width:
                nxt = newl[k + 1][len(rest):].split(" ")[0]
                fits_used = len(ln) + 1 + len(nxt) <= (used or width)
                fits_asked = len(ln) + 1 + len(nxt) <= width
                print(f"     short line {s + k} ({len(ln)}): next word {nxt[:70]!r} ({len(nxt)}) fits at used width: {fits_used}; at asked: {fits_asked}")
    else:
        print(line)
