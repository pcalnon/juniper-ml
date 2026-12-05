# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'code_trees.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the AST (module docstring dropped) of several builders pairwise with the first one given.

Usage: python3 -I code_trees.py <builder> [<builder> ...]
"""

import ast
import sys
from pathlib import Path


def code_tree(path):
    mod = ast.parse(Path(path).read_text(encoding="utf-8"))
    if mod.body and isinstance(mod.body[0], ast.Expr) and isinstance(getattr(mod.body[0], "value", None), ast.Constant):
        mod.body = mod.body[1:]
    return ast.dump(mod)


def main():
    paths = sys.argv[1:]
    base = code_tree(paths[0])
    for p in paths[1:]:
        print(f"{p}: code equal to {paths[0]}: {code_tree(p) == base}")


if __name__ == "__main__":
    main()
