# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_new_banners.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 3: do the round-19 and round-20 handoffs' new SUPERSEDED banners reproduce by round 19's
span-safe rule at 117 with their ``> `` prefix, from round 20's banner sources?

Usage: python3 p03_new_banners.py <orch dir> <frozen r19 handoff> <frozen r20 handoff>
"""

import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p01", HERE / "p01_block_checks.py")
p01 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p01)


def banner_lines(path):
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    i = next(k for k, ln in enumerate(lines) if ln.startswith("> **SUPERSEDED**"))
    out = []
    for ln in lines[i:]:
        if not ln.startswith(">"):
            break
        out.append(ln)
    return i + 1, out


def main():
    orch = Path(sys.argv[1])
    for name, frozen in (("banner_r19_handoff", sys.argv[2]), ("banner_r20_handoff", sys.argv[3])):
        src = re.sub(r"\s+", " ", (orch / f"{name}.txt").read_text(encoding="utf-8")).strip()
        w = (orch / f"{name}_w.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
        q = (orch / f"{name}_q.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
        start, fb = banner_lines(frozen)
        print(f"{name}: frozen banner at line {start}, {len(fb)} lines, widest {max(map(len, fb))}; _w {len(w)} lines widest {max(map(len, w))}; _q {len(q)} lines widest {max(map(len, q))}")
        print(f"  frozen == _q: {fb == q}; _q == '> ' + _w: {q == ['> ' + x for x in w]}")
        for width in (115, 116, 117):
            good = p01.good_wrap(src, width, "> ", "> ")
            print(f"  rule at {width} incl. prefix: equal to frozen: {good == fb}")
        g0 = p01.good_wrap(src, 115, "", "")
        print(f"  rule at 115 then '> ' prefixed equal to frozen: {['> ' + x for x in g0] == fb}")
        odd = [start + i for i, ln in enumerate(fb) if ln.count("`") % 2]
        over = [start + i for i, ln in enumerate(fb) if len(ln) > 117]
        print(f"  odd-backtick lines {odd}; over 117 {over}; last line {len(fb[-1])}")
        njoin = " ".join(ln[2:].strip() for ln in fb)
        print(f"  frozen text equals its source text: {njoin == src}")


if __name__ == "__main__":
    main()
