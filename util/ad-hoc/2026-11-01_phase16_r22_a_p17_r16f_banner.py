# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_r16f_banner.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 17: the exact replacement for the round-16-frozen handoff's banner end, built by round 21's
builder ``grow()`` (q prefix, width 117) from the frozen file's line 17, with one phrase pair that appends the bar
sentence round 21 gave the round-15 banner. Prints the old and new lines and whether the words are as intended.

Usage: python3 p17_r16f_banner.py <round-21 builder> <frozen round-16-frozen handoff>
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
old = "Its merge approval of 2026-10-29 was granted again in the session that ran rounds 17 and 18."
new = (old + " Its step 5's \"Add no driver default before the stack's next relaunch\" now waits on the owner's ruling on"
       " h1025's menu instead, which the trio's stop of 2026-10-30 lets the owner give with no relaunch (round 22, from"
       " Lane 16P-R21B's MAJOR 2).")
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    end, out = b21.grow(lines, 16, 17, "> ", "> ", 117, [[old, new]], 17)
print(f"window 16-{end}; warnings: {buf.getvalue().strip() or 'none'}")
print("OLD:")
for k in range(16, end + 1):
    print(f"  {k} ({len(lines[k - 1])}) {lines[k - 1]}")
print("NEW:")
for ln in out:
    print(f"  ({len(ln)}) {ln}")
