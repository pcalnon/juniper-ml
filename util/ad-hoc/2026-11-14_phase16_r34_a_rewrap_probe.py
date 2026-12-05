#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'rewrap_probe.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A: for a window of a file (new lines a..b at a root), join it as the builder does and wrap it at each
width from <width> down to <width>-10 with the builder's own wrap() and opens(), printing for each width how many
lines result, the widest, and each continuation line that would open a block (the builder's cause for a narrower
retry). The builder is imported from a scratch copy (tools/r34_spec_build.py), never run.

usage: rewrap_probe.py <root> <path> <a> <b> <first indent> <rest indent> <width>
"""
import importlib.util
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("sb", here / "tools" / "r34_spec_build.py")
sb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sb)

root, path, a, b, fi, ri, width = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6], int(sys.argv[7])
first, rest = sb.prefix(fi), sb.prefix(ri)
lines = Path(root, path).read_text(encoding="utf-8").split("\n")
text = " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:b]])
actual = lines[a - 1:b]
print(f"{path} :{a}-{b}: {len(actual)} lines as frozen, widest {max(len(x) for x in actual)}")
for w in range(width, width - 11, -1):
    out = sb.wrap(text, w, first, rest)
    openers = [(k, ln[len(rest):][:40]) for k, ln in enumerate(out[1:], start=1) if sb.opens(ln[len(rest):], rest)]
    same = out == actual
    print(f"  width {w}: {len(out)} lines, widest {max(len(x) for x in out)}, openers {len(openers)} {openers[:3]}{'  == FROZEN TEXT' if same else ''}")
    if not openers:
        break
