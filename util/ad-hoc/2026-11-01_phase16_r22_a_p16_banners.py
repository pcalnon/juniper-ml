# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_banners.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 16: does each banner reproduce, paragraph by paragraph, by round 21's builder ``wrap()`` at
117 with ``> `` before every line? A banner is the run of ``>`` lines from the first one; a bare ``>`` line splits
paragraphs. For each paragraph prints its line range, whether the rewrap equals the file, the widest line, any line
starting ``>  ``, and the first differing line.

Usage: python3 p16_banners.py <round-21 builder> <file> [<file> ...]
"""

import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b21", sys.argv[1])
b21 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b21)

for f in sys.argv[2:]:
    lines = Path(f).read_text(encoding="utf-8").split("\n")
    start = next(i for i, ln in enumerate(lines) if ln.startswith(">"))
    end = start
    while end < len(lines) and lines[end].startswith(">"):
        end += 1
    paras, cur = [], []
    for k in range(start, end):
        if lines[k].strip() == ">":
            if cur:
                paras.append(cur)
            cur = []
        else:
            cur.append(k)
    if cur:
        paras.append(cur)
    print(Path(f).name)
    for p in paras:
        text = " ".join(lines[k][1:].strip() for k in p)
        out = b21.wrap(text, 117, "> ", "> ")
        got = [lines[k] for k in p]
        same = out == got
        dbl = [k + 1 for k in p if lines[k].startswith(">  ")]
        widest = max(len(x) for x in got)
        first_diff = next((p[i] + 1 for i in range(min(len(out), len(got))) if out[i] != got[i]), None)
        print(f"   lines {p[0] + 1}-{p[-1] + 1}: reproduces={same} widest={widest} '>  ' lines {dbl} first diff {first_diff} ({len(got)} vs {len(out)} lines)")
