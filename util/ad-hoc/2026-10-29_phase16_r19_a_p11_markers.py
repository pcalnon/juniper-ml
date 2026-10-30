# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19A (replay and re-derivation of round 18's generated pass, its template's assembly, records, probes and its two hand edits) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 19, lane A, probe 11: detect-private-key markers, read from pre-commit's cached hook, against round 18's files.

1. Reads BLACKLIST from the cached pre-commit-hooks v6.0.0 detect_private_key.py by AST (this file holds no marker).
2. Evaluates the MARKERS list of p18's lane source and of its archived copy (each from its own B constant), and
   compares the two values and each with BLACKLIST as a set.
3. Counts whole markers (as bytes) in each file given after "--", printing only file names and counts.

Usage: python3 p11_markers.py <cached detect_private_key.py> <p18 source> <p18 archived> -- FILE [FILE ...]
"""

import ast
import sys
from pathlib import Path

args = sys.argv[1:]
sep = args.index("--")
hook, src, arch = (Path(x) for x in args[:3])
files = [Path(x) for x in args[sep + 1:]]


def assigned(tree, name):
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return node.value
    raise SystemExit(f"{name} not assigned")


black = ast.literal_eval(assigned(ast.parse(hook.read_text(encoding="utf-8")), "BLACKLIST"))
print(f"hook markers: {len(black)}")


def markers(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    b = ast.literal_eval(assigned(tree, "B"))
    expr = ast.Expression(assigned(tree, "MARKERS"))
    return eval(compile(expr, str(path), "eval"), {"__builtins__": {}}, {"B": b})  # nosec B307 - a list of string concatenations, from a file this lane read


ms, ma = markers(src), markers(arch)
print(f"p18 source MARKERS: {len(ms)}; archived MARKERS: {len(ma)}; equal values: {ms == ma}")
print(f"archived MARKERS as a set equals the hook's ten: {set(m.encode() for m in ma) == set(black)}")
print(f"each source/archived entry equal in order: {[a == b for a, b in zip(ms, ma)]}")
total = 0
for f in files:
    data = f.read_bytes()
    n = sum(data.count(m) for m in black)
    total += n
    if n:
        print(f"WHOLE MARKER in {f}: {n}")
print(f"scanned {len(files)} files; whole markers: {total}")
