#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_newranges.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 04: for each of round 24's 24 substitutions, print the line range its old text held at
da8a682d and the range its new text holds at c356c26c.
Run: python3 p04_newranges.py <pass.py> <da8a_root> <c356_root>"""
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("pass_r24", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
before, after = Path(sys.argv[2]), Path(sys.argv[3])


def where(text, frag):
    pos = text.find(frag)
    if pos < 0 or text.count(frag) != 1:
        return None
    a = text[:pos].count("\n") + 1
    return a, a + frag.count("\n")


for k, (path, old, new) in enumerate(mod.SUBS):
    b = (before / path).read_text(encoding="utf-8")
    a = (after / path).read_text(encoding="utf-8")
    ob = where(b, old)
    na = where(a, new)
    print(f"{k:2d} {Path(path).name[:40]:40s} old da8a :{ob[0]}-{ob[1]}  new c356 :{na[0]}-{na[1]}")
