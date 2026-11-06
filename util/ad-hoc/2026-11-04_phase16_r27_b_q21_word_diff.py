#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q21_word_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: for each (old, new) pair in a correction pass's SUBS list, print the
word-level changes between old and new (whitespace-normalised), so that every changed word can
be checked against the finding it answers. Reads the pass from a copy (never runs it).
Usage: q21_word_diff.py <pass copy.py>
"""
import ast
import difflib
import sys
from pathlib import Path


def main():
    tree = ast.parse(Path(sys.argv[1]).read_text(encoding="utf-8"))
    consts = {}
    subs = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                consts[name] = node.value.value
            if name == "SUBS":
                subs = node.value
    def val(node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            return consts.get(node.id, "")
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return val(node.left) + val(node.right)
        return "<expr>"

    for k, elt in enumerate(subs.elts, 1):
        f, old, new = elt.elts
        fname = consts.get(f.id, f.id) if isinstance(f, ast.Name) else f.value
        o = val(old)
        n = val(new)
        ow, nw = o.split(), n.split()
        sm = difflib.SequenceMatcher(a=ow, b=nw, autojunk=False)
        print(f"== {k} {Path(fname).name[:60]}")
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag != "equal":
                print(f"   {tag}: [{' '.join(ow[i1:i2])[:300]}] -> [{' '.join(nw[j1:j2])[:500]}]")


if __name__ == "__main__":
    main()
