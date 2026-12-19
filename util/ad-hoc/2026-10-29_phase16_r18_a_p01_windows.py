# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check each substitution of round 17's pass against a2c5572e's files and the spec: old text byte for byte from its
lines, words kept apart from the spec's phrases, indentation, block openers, code spans (backtick parity) and widths.

Usage: python3 p01_windows.py <a2c5572e tree> <spec> <pass.py> <gen.py>
"""

import importlib.util
import re
import sys
from pathlib import Path

tree, spec, passpy, genpy = (Path(a) for a in sys.argv[1:5])


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m


gen = load("gen_r15_mod", genpy)
pm = load("pass_r17_mod", passpy)
consts = {k: getattr(pm, k) for k in ("LEDGER", "H_1025", "H_PARENT", "PR_DRAFT", "ARCHIVE_RUNS", "H_R14", "H_R15")}
texts = {k: (tree / v).read_text(encoding="utf-8") for k, v in consts.items()}
blocks = gen.parse(spec)
subs = pm.SUBS
assert len(blocks) == len(subs), (len(blocks), len(subs))
OPEN = re.compile(r"([-*+] |#|\d+[.)] |>|\|)")
for i, (blk, (path, old, new)) in enumerate(zip(blocks, subs)):
    kind, const = blk["head"][0], blk["head"][1]
    assert consts[const] == path, (i, const, path)
    text = texts[const]
    lines = text.split("\n")
    assert text.count(old) == 1, (i, "old count", text.count(old))
    off = text.index(old)
    start = text[:off].count("\n") + 1
    end = start + old.count("\n")
    whole_lines = "\n".join(lines[start - 1:end]) == old
    print(f"[{i:2d}] {kind:5s} {const:12s} old=lines {start}-{end} whole-lines={whole_lines}")
    if kind != "WIN":
        continue
    a, b = int(blk["head"][2]), int(blk["head"][3])
    first, rest, width = gen.prefix(blk["head"][4]), gen.prefix(blk["head"][5]), int(blk["head"][6])
    if start != a:
        print(f"     START MISMATCH: asked {a}, old starts {start}")
    oldl = old.split("\n")
    newl = new.split("\n")
    # words: old joined with the spec's pairs applied, against new joined
    def joined(ls):
        parts = [ls[0][len(first):]] + [x[len(rest):] for x in ls[1:]]
        return " ".join(p.strip() for p in parts)
    oj = joined(oldl)
    for po, pn in gen.win_pairs(blk["body"]):
        assert oj.count(po) == 1, (i, po)
        oj = oj.replace(po, pn, 1)
    nj = joined(newl)
    print(f"     words-kept-apart-from-phrases={oj.split() == nj.split()} exact-joined={oj == nj}")
    # indentation
    bad_ind = []
    for k, ln in enumerate(newl):
        want = first if k == 0 else rest
        if not ln.startswith(want) or (len(ln) > len(want) and ln[len(want)] == " "):
            bad_ind.append(k)
    old_ind = [len(x) - len(x.lstrip(" ")) for x in oldl]
    new_ind = [len(x) - len(x.lstrip(" ")) for x in newl]
    print(f"     indent old={sorted(set(old_ind))} new={sorted(set(new_ind))} first={len(first)!r} rest={len(rest)!r} bad={bad_ind}")
    # block openers on continuation lines
    o_open = [k for k, x in enumerate(oldl[1:], 1) if OPEN.match(x[len(rest):])]
    n_open = [(k, x[len(rest):][:30]) for k, x in enumerate(newl[1:], 1) if OPEN.match(x[len(rest):])]
    print(f"     openers old={o_open} new={n_open}")
    # backticks
    o_odd = [k for k, x in enumerate(oldl) if x.count("`") % 2]
    n_odd = [k for k, x in enumerate(newl) if x.count("`") % 2]
    print(f"     odd-backtick lines old={o_odd} new={n_odd}")
    # widths
    print(f"     width asked {width}: old max {max(len(x) for x in oldl)}, new max {max(len(x) for x in newl)}; new lines {len(newl)} old {len(oldl)}")
    # trailing spaces or hard breaks in old
    hard = [k for k, x in enumerate(oldl) if x.endswith("  ") or x.endswith("\\")]
    trail = [k for k, x in enumerate(oldl) if x != x.rstrip()]
    print(f"     old hard breaks {hard} trailing ws {trail}")
    # short lines in new (other than last) under 80% of width
    short = [(k, len(x)) for k, x in enumerate(newl[:-1]) if len(x) < 0.8 * width]
    if short:
        print(f"     new short non-final lines: {short}")
    # the line after the window and before it
    after = lines[end] if end < len(lines) else None
    before = lines[start - 2] if start >= 2 else None
    print(f"     before={before[:60]!r}")
    print(f"     after ={after[:60] if after is not None else None!r}")
