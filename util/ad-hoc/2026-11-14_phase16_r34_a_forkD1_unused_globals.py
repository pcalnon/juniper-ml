#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD1/unused_globals.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D1 (Lane 16P-R34A): list module-level names a Python file assigns and never reads (by ast: a Name stored at
module level, never loaded anywhere in the module, not in __all__, not a dunder). A lead for CodeQL's
py/unused-global-variable, not a reimplementation of it. Nothing is imported or run.

usage: unused_globals.py <file.py> [<file.py> ...]
"""
import ast
import sys
from pathlib import Path

total = 0
for arg in sys.argv[1:]:
    tree = ast.parse(Path(arg).read_text(encoding="utf-8"))
    stored = {}
    for node in tree.body:
        targets = []
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
            targets = [node.target]
        for t in targets:
            for n in ast.walk(t):
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                    stored.setdefault(n.id, node.lineno)
    loaded = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    unused = sorted((ln, name) for name, ln in stored.items() if name not in loaded and not (name.startswith("__") and name.endswith("__")))
    if unused:
        total += len(unused)
        print(f"{Path(arg).name}: " + ", ".join(f"{name} (:{ln})" for ln, name in unused))
print(f"# {total} module-level names assigned and never read, in {len(sys.argv) - 1} files")
