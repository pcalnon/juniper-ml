# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_rewrap_705.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 15: rewrap h1025's Changed-list item from its first line (frozen :705) with round 21's builder
``grow()`` at 118 (first prefix 2 spaces, rest 4), no phrase changed, to give the exact replacement for the
window-start seam at :705. Prints the old and new lines with their widths.

Usage: python3 p15_rewrap_705.py <round-21 builder> <frozen h1025> <first> <last>
"""

import contextlib
import importlib.util
import io
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b21", sys.argv[1])
b21 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b21)
lines = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
a, b = int(sys.argv[3]), int(sys.argv[4])
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    end, out = b21.grow(lines, a, b, "  ", "    ", 118, [], len(lines))
print(f"window {a}-{end}, stop {b21.STOPS[-1]}; warnings: {buf.getvalue().strip() or 'none'}")
print("OLD:")
for k in range(a, end + 1):
    print(f"  {k} ({len(lines[k - 1])}) {lines[k - 1]}")
print("NEW:")
for ln in out:
    print(f"  ({len(ln)}) {ln}")
old_words = " ".join(" ".join(lines[a - 1:end]).split())
new_words = " ".join(" ".join(out).split())
print("words unchanged:", old_words == new_words)
