# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p02_new_ranges.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 02: where each of round 16's 21 new texts sits in a2c5572e's copy of its file.

Prints, per substitution, the 1-based first and last line of the new text in the frozen file and whether it occurs
exactly once there, so the rewrapped windows can be printed with the archived show.py at their a2c5572e lines.

Usage: python3 p02_new_ranges.py <pass.py> <frozen_tree_root>
"""

import importlib.util
import sys
from pathlib import Path

pass_path, root = Path(sys.argv[1]), Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("pass_r16", pass_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
for idx, (path, old, new) in enumerate(mod.SUBS):
    text = (root / path).read_text(encoding="utf-8")
    n = text.count(new)
    pos = text.find(new)
    first = text[:pos].count("\n") + 1
    last = first + new.count("\n")
    print(f"[{idx:2d}] {Path(path).name[:58]:58s} occurs={n} lines {first}-{last} ({last - first + 1} lines; old had {old.count(chr(10)) + 1})")
