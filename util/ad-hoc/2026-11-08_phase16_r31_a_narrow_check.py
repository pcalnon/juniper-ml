#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'narrow_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For every GROW block of round 30's spec whose widest new line is under its width, show why the builder narrowed:
wrap the block's new text (joined from the spec's new lines) at each width from the block's width down, and print, per
width, the first continuation line that opens a block (by the builder's own ``opens``). Run from this directory."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCH = HERE.parent.parent / "phase16-round30/orch"
spec = importlib.util.spec_from_file_location("b30", HERE / "arch_spec_build.py")
b30 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b30)

src = b30.parse(ORCH / "r30_spec_src.txt")
built = b30.parse(ORCH / "r30_spec.txt")
for s, e in zip(src, built):
    if s["head"][0] != "GROW":
        continue
    first, rest, width = b30.prefix(s["head"][4]), b30.prefix(s["head"][5]), int(s["head"][6])
    body = [ln for ln in e["body"] if not ln.startswith("{{+ ")]
    j = body.index(">>>")
    new = [ln for ln in body[j + 1:] if ln.strip() or True]
    while new and not new[-1].strip():
        new.pop()
    widest = max(len(x) for x in new)
    if widest >= width - 1:
        continue
    text = " ".join([new[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in new[1:]])
    print(f"{s['head'][1]} {s['head'][2]}-{s['head'][3]} width {width}, widest new line {widest}")
    for w in range(width, width - 11, -1):
        out = b30.wrap(text, w, first, rest)
        bad = [ln for ln in out[1:] if b30.opens(ln[len(rest):], rest)]
        print(f"   w={w}: {'opens: ' + repr(bad[0][:50]) if bad else 'clean'}; equals the new lines: {out == new}")
        if not bad:
            break
