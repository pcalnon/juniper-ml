# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_hand_edit_values.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 8: do the two G5 hand edits build the same strings? Evaluates a module-level assignment
(``TARGETS`` in lane b's p05, ``EDITS`` in lane o's brief builder) in the scratch source and in the archived file,
with only ``Path`` and ``str`` available, and compares the values. Prints booleans and lengths, no values.

Usage: python3 p08_hand_edit_values.py <source> <archived> <NAME>
"""

import ast
import sys
from pathlib import Path


def value(path, name):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            code = compile(ast.Expression(node.value), path, "eval")
            return eval(code, {"__builtins__": {}, "Path": Path, "str": str})  # nosec B307 - a literal list of strings
    raise SystemExit(f"{name} not found in {path}")


a, b = value(sys.argv[1], sys.argv[3]), value(sys.argv[2], sys.argv[3])
print(f"{sys.argv[3]}: equal {a == b}; items {len(a)} and {len(b)}")
