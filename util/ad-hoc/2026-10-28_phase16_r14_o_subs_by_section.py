# Archived 2026-10-28: Phase 16 review, round 14, The orchestrator of round 14 (its reads: the round-13 pass's substitutions by section, the excluded files no listing recognises by blob id, the CodeQL fixer's edits, G5 and G-TMP on named files, and the util/ad-hoc census of the E2E run directory's defaults) (lane 'o').
# Its own probe, copied from the lane's scratch path 'subs_by_section.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Map each substitution of a Phase 16 round pass to its file and the section comment before it."""

import ast
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text(encoding="utf-8")
lines = src.splitlines()
tree = ast.parse(src)
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "SUBS":
        for k, elt in enumerate(node.value.elts):
            fname = elt.elts[0].id
            j = elt.lineno - 2
            while j >= 0 and not lines[j].lstrip().startswith("# ===="):
                j -= 1
            print(f"{k:2d} {fname:12s} {lines[j].strip()[7:120] if j >= 0 else '?'}")
