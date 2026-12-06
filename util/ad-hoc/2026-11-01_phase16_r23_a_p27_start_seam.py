# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p27_start_seam.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 27: the window-start warning on synthetic known inputs, round 22's builder against round 21's.

A window on line 2 whose line 1 opens a list item; the warning should fire only where the item's content begins at
the window's rest indent and the window's first token fits on line 1.
Run from tmp/phase16-round23/lane16PR23A:
    python3 p27_start_seam.py
"""

import contextlib
import importlib.util
import io
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


new, old = load(HERE / "arch_spec_build.py", "n"), load(HERE / "arch_r21_spec_build.py", "o")
CASES = [
    ("bullet, content at rest (2), fits", ["- short item", "  word continues here"], "  ", 40, True),
    ("numbered 1., content at rest (3), fits", ["1. short item", "   word continues here"], "   ", 40, True),
    ("numbered 10., content at rest (4), fits", ["10. short item", "    word continues here"], "    ", 40, True),
    ("nested bullet at 2, content at 4, fits", ["  - short item", "    word continues here"], "    ", 40, True),
    ("bullet, rest deeper (4) than content (2)", ["- short item", "    word continues here"], "    ", 40, False),
    ("bullet, content at rest, token does not fit", ["- " + "x" * 34, "  wordy continues here"], "  ", 40, False),
]
for label, lines, rest, width, want in CASES:
    got = []
    for mod in (new, old):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.grow(lines, 2, 2, rest, rest, width, [], 2)
        got.append("window-start seam" in buf.getvalue())
    print(f"{label:46s} want {want!s:5s} r22 {got[0]!s:5s} r21 {got[1]!s:5s} {'OK' if got[0] == want else 'WRONG'}")
