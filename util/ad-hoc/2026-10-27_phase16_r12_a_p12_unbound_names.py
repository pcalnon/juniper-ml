#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_unbound_names.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p12: names a module loads but never binds anywhere (a coarse NameError screen), by ast.

Counts a name as bound if any import, def, class, argument, assignment target, ``for``/``with``/``except`` target,
comprehension target or ``global`` declaration in the file binds it, or it is a builtin. Coarse on purpose: it misses
a use before a later binding, and never over-reports a name bound anywhere. Prints file names and the names only.

Usage: python3 p12_unbound_names.py FILE [FILE ...]
"""

import ast
import builtins
import sys


def unbound(path):
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    bound = set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__spec__", "__builtins__"}
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            bound |= {(a.asname or a.name).split(".")[0] for a in n.names}
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(n.name)
        elif isinstance(n, ast.arg):
            bound.add(n.arg)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            bound.add(n.id)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            bound.add(n.name)
        elif isinstance(n, ast.Global):
            bound |= set(n.names)
        elif isinstance(n, ast.MatchAs) and n.name:
            bound.add(n.name)
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    return sorted(used - bound)


def main():
    hits = 0
    for p in sys.argv[1:]:
        u = unbound(p)
        if u:
            hits += 1
            print(f"{p.split('/')[-1]}: {u}")
    print(f"{hits} of {len(sys.argv) - 1} files load a name they never bind")
    return 0


if __name__ == "__main__":
    sys.exit(main())
