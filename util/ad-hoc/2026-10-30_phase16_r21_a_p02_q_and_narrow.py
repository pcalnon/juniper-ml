# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_q_and_narrow.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 2: the four quote-prefixed GROW blocks against a correct span-safe wrap, and the width the
spec builder fell back to for h1025's 142-188 window, with the continuation lines that made it narrow.

Usage: python3 p02_q_and_narrow.py <spec src> <spec out> <base root> FILECONST=path ...
"""

import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p01", HERE / "p01_block_checks.py")
p01 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p01)

OPENS = re.compile(r"([-*+] |#|\d+[.)] |\||> )")


def builder_wrap(text, width, first, rest):
    """The spec builder's wrap, verbatim in effect (its first-token test is cur.strip())."""
    lines, cur = [], first
    for tok in p01.tokens(text):
        lead = first if not lines else rest
        if cur.strip() and len(cur) + 1 + len(tok) > width:
            lines.append(cur)
            cur = rest + tok
        else:
            cur = (cur + " " + tok) if cur.strip() else (lead + tok)
    lines.append(cur)
    return lines


def main():
    src, out = sys.argv[1], sys.argv[2]
    root = Path(sys.argv[3])
    files = dict(a.split("=", 1) for a in sys.argv[4:])
    texts = {c: (root / p).read_text(encoding="utf-8").split("\n") for c, p in files.items()}
    sblocks, oblocks = p01.parse(src), p01.parse(out)
    for k, (sb, ob) in enumerate(zip(sblocks, oblocks)):
        if sb["head"][0] != "GROW":
            continue
        const = sb["head"][1]
        old, new, _tail = p01.exact_parts(ob["body"])
        a = int(sb["head"][2])
        end = a + len(old) - 1
        lines = texts[const]
        first, rest, width = p01.prefix(sb["head"][4]), p01.prefix(sb["head"][5]), int(sb["head"][6])
        text = " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:end]])
        for p_old, p_new in p01.pairs_of(sb["body"]):
            text = text.replace(p_old, p_new, 1)
        used = None
        for w in range(width, width - 11, -1):
            o = builder_wrap(text, w, first, rest)
            if o == new:
                used = w
                break
        if sb["head"][4] == "q" or used != width:
            print(f"[{k:2d}] {const} {a}-{end}: builder width used {used} (asked {width})")
            if used != width:
                for w in range(width, (used or width - 10) - 1, -1):
                    o = builder_wrap(text, w, first, rest)
                    hits = [(i + 1, ln[len(rest):len(rest) + 12]) for i, ln in enumerate(o[1:], 1) if OPENS.match(ln[len(rest):])]
                    print(f"      at {w}: {len(o)} lines; continuation lines that the rule calls openers: {hits}")
            good = p01.good_wrap(text, width, first, rest)
            print(f"      correct span-safe wrap at {width}: {len(good)} lines; frozen {len(new)} lines")
            if sb["head"][4] == "q":
                for i in range(max(len(good), len(new))):
                    g = good[i] if i < len(good) else "<none>"
                    f = new[i] if i < len(new) else "<none>"
                    mark = "  " if g == f else "!!"
                    print(f"   {mark} correct ({len(g):3d}) {g}")
                    if g != f:
                        print(f"   {mark} frozen  ({len(f):3d}) {f}")
            # does a correct wrap at the asked width open a real CommonMark block on a continuation line?
            real = re.compile(r"([-*+] |#{1,6}( |$)|\d{1,9}[.)] |\||>)")
            hits = [(i + 1, ln[len(rest):len(rest) + 14]) for i, ln in enumerate(good[1:], 1) if real.match(ln[len(rest):])]
            print(f"      correct wrap at {width}: continuation lines opening a real CommonMark block: {hits}")


if __name__ == "__main__":
    main()
