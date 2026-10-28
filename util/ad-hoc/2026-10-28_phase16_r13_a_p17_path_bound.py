#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_path_bound.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 17: each of the 83 files carrying the G5 tool's marker binds ``Path`` at module level (a
top-level ``from pathlib import Path``), and where its tool-added import line sits relative to the module's last
top-level import (the ast rule) and to the old line-regex rule."""

import ast
import importlib.util
import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("g5", HERE / "tools" / "g5_cc2.py")
g5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g5)
with tarfile.open(HERE / "adhoc_cc2.tar") as tf:
    files = {m.name: tf.extractfile(m).read().decode() for m in tf.getmembers() if m.isfile() and m.name.endswith(".py")}
marked = sorted(f for f, t in files.items() if g5.MARKER in t.splitlines(keepends=True))
unbound, with_added, old_vs_ast = [], 0, []
IMPORT = re.compile(r"^(import |from \S+ import )")
for f in marked:
    t = files[f]
    body = ast.parse(t).body
    if not any(isinstance(n, ast.ImportFrom) and n.module == "pathlib" and any(a.name == "Path" and a.asname is None for a in n.names) for n in body):
        unbound.append(f)
    if g5.ADDED in t.splitlines(keepends=True):
        with_added += 1
        rev = g5.reverse(t)
        lines = rev.splitlines(keepends=True)
        old_at = max((j for j, ln in enumerate(lines) if IMPORT.match(ln)), default=None)
        nodes = [n for n in ast.parse(rev).body if isinstance(n, (ast.Import, ast.ImportFrom))]
        ast_at = nodes[-1].end_lineno - 1 if nodes else None
        if old_at != ast_at:
            old_vs_ast.append((f.split("/")[-1], old_at + 1 if old_at is not None else None, ast_at + 1 if ast_at is not None else None))
print("marked", len(marked), "| without a module-level 'from pathlib import Path':", unbound)
print("carrying the tool's import line:", with_added)
print("files where the old regex rule and the ast rule pick different lines (1-based, in the reversed text):", old_vs_ast)
