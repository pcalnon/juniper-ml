# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'shortall.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: list every early paragraph break in a whole Markdown file (a line whose paragraph continues on the
next line with a first token that would fit at the width), fences and block-quote banners included as their own
paragraphs. Usage: python3 shortall.py <file> [width]
"""

import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("sl", Path(__file__).with_name("shortlines.py"))
sl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sl)

lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
w0 = int(sys.argv[2]) if len(sys.argv) > 2 else 118
inside, fence = False, []
for ln in lines:
    if ln.lstrip().startswith(("```", "~~~")):
        fence.append(True)
        inside = not inside
    else:
        fence.append(inside)
for n in range(1, len(lines)):
    a, b = lines[n - 1], lines[n]
    if fence[n - 1] or fence[n]:
        continue
    k = sl.cont(a, b)
    if k is None:
        continue
    w = 117 if a.startswith("> ") else w0
    t = sl.toks(b[k:].strip())[0]
    if len(a) + 1 + len(t) <= w:
        print(f"line {n} ({len(a)}) could take {t[:30]!r}")
