# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'show_moves.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the MOVES of an archived move tool, selected by file name, in full (repr), one per entry.

Usage: python3 -I show_moves.py <archived move tool> <file name> [<file name> ...]
"""

import ast
import sys
from pathlib import Path


def ev(node):
    """Evaluate a literal that may hold string concatenations by an explicit +."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return ev(node.left) + ev(node.right)
    if isinstance(node, (ast.List, ast.Tuple)):
        vals = [ev(e) for e in node.elts]
        return vals if isinstance(node, ast.List) else tuple(vals)
    return ast.literal_eval(node)


def main():
    src = Path(sys.argv[1]).read_text(encoding="utf-8")
    names = set(sys.argv[2:])
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "MOVES":
            moves = ev(node.value)
            for k, (name, old, new) in enumerate(moves):
                if name in names:
                    print(f"--- move {k} ({name})")
                    print("OLD:", old)
                    print("NEW:", new)


if __name__ == "__main__":
    main()
