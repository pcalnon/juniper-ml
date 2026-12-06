# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'code_eq.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare archived spec builders' code with their module docstrings dropped (Lane 16P-R32A item 2).

Usage: python3 -B code_eq.py builders/r25.py builders/r26.py ...
Prints, for each consecutive pair and against the last, whether the AST (module docstring removed) is equal.
"""

import ast
import sys
from pathlib import Path


def code_tree(p):
    tree = ast.parse(Path(p).read_text(encoding="utf-8"))
    body = tree.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
        body = body[1:]
    tree.body = body
    return ast.dump(tree, include_attributes=False)


def main():
    paths = sys.argv[1:]
    trees = {p: code_tree(p) for p in paths}
    for a, b in zip(paths, paths[1:]):
        print(f"{a} vs {b}: {'EQUAL' if trees[a] == trees[b] else 'DIFFERENT'}")
    last = paths[-1]
    for a in paths[:-1]:
        print(f"{a} vs {last}: {'EQUAL' if trees[a] == trees[last] else 'DIFFERENT'}")


if __name__ == "__main__":
    main()
