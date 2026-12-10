# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_old_window_structure.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 03: does any WIN block of round 16's spec join lines that were not one paragraph?

For each WIN block, take the old window as the pass replaces it (its old text, in cb1186d2's file), and report any
line after the first that, once its prefix is removed, would open a block (list item, heading, quote, table row,
fence), any blank line, any hard line break (two trailing spaces or a trailing backslash), and the line before and
after the window, so a window that swallowed a list item or stopped mid-sentence shows up.

Usage: python3 p03_old_window_structure.py <pass.py> <spec.txt> <base_tree_root>
"""

import importlib.util
import re
import sys
from pathlib import Path

pass_path, spec_path, root = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
spec = importlib.util.spec_from_file_location("pass_r16", pass_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

heads = [ln[3:].partition(" | ")[0].split() for ln in spec_path.read_text(encoding="utf-8").split("\n") if ln.startswith("@@ ")]
OPEN = re.compile(r"([-*+] |#|\d+[.)] |>|\||```|~~~)")
for idx, ((path, old, _new), head) in enumerate(zip(mod.SUBS, heads)):
    if head[0] != "WIN":
        continue
    first = "> " if head[4] == "q" else " " * int(head[4])
    rest = "> " if head[5] == "q" else " " * int(head[5])
    text = (root / path).read_text(encoding="utf-8")
    lines = text.split("\n")
    pos = text.find(old)
    a = text[:pos].count("\n") + 1
    olines = old.split("\n")
    b = a + len(olines) - 1
    print(f"[{idx:2d}] {Path(path).name[:50]} old {a}-{b} first={first!r} rest={rest!r}")
    for k, ln in enumerate(olines[1:], start=1):
        body = ln[len(rest):] if ln.startswith(rest) else ln
        if not ln.strip():
            print(f"     !! blank line inside window at {a + k}")
        elif OPEN.match(body):
            print(f"     !! line {a + k} opens a block: {ln[:70]!r}")
    for k, ln in enumerate(olines):
        if ln.endswith("  ") or ln.endswith("\\"):
            print(f"     !! hard break at {a + k}: {ln[-20:]!r}")
    before = lines[a - 2] if a >= 2 else ""
    after = lines[b] if b < len(lines) else ""
    print(f"     line before ({a - 1}): {before[:90]!r}")
    print(f"     line after  ({b + 1}): {after[:90]!r}")
