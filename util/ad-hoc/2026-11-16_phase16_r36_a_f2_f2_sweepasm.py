# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f2/f2_sweepasm.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 of Lane 16P-R36A (round 36): re-derive the assembly of round 35's o/r35_sweep_classes.py.

Checks, reading round 35's files only: the block file equals rd_sweep.py's lines 20-113; the tail file equals the
copied form's lines 100 to its end; the tool equals head + block + tail byte for byte; the CLASSES dicts of the tool
and of rd_sweep.py are equal by ast.literal_eval, in order, with their count; the copied form's CLASSES count; what
the copied form's lines 100-101 hold (the first cut began at 102); and that the tool's code outside CLASSES equals
the copied form's outside CLASSES (by ast, docstrings dropped). Read-only. Usage: python3 -B f2_sweepasm.py <r35 dir>
"""

import ast
import sys
from pathlib import Path


def classes_of(text):
    tree = ast.parse(text)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLASSES" for t in node.targets):
            return ast.literal_eval(node.value)
    return None


def code_without_classes(text):
    tree = ast.parse(text)
    body = tree.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
        body = body[1:]
    body = [n for n in body if not (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLASSES" for t in n.targets))]
    tree.body = body
    return ast.dump(tree)


def main():
    r = Path(sys.argv[1])
    rd = (r / "orch/fork_rd/rd_sweep.py").read_text(encoding="utf-8")
    tool = (r / "o/r35_sweep_classes.py").read_text(encoding="utf-8")
    copied = (r / "orch/pre_hand/r35_sweep_classes.py.copied.txt").read_text(encoding="utf-8")
    head = (r / "orch/r35_sweep_classes_head.txt").read_text(encoding="utf-8")
    block = (r / "orch/r35_sweep_classes_block_from_fork.txt").read_text(encoding="utf-8")
    tail = (r / "orch/r35_sweep_classes_tail.txt").read_text(encoding="utf-8")
    rd_lines = rd.splitlines(keepends=True)
    cp_lines = copied.splitlines(keepends=True)
    print("block == rd_sweep.py lines 20-113:", block == "".join(rd_lines[19:113]))
    print("rd_sweep.py line 20:", rd_lines[19].rstrip()[:40], "| line 113:", rd_lines[112].rstrip()[:60], "| line 114:", rd_lines[113].rstrip()[:20])
    print("tail == copied lines 100-end:", tail == "".join(cp_lines[99:]))
    print("copied lines 100-101:", [ln.rstrip() for ln in cp_lines[99:101]])
    print("tool == head + block + tail:", tool == head + block + tail)
    mine, fork, old = classes_of(tool), classes_of(rd), classes_of(copied)
    print(f"classes: tool {len(mine)}, rd_sweep {len(fork)}, copied form {len(old)}; equal in order: {list(mine.items()) == list(fork.items())}")
    print("tool's code outside CLASSES equals the copied form's (docstring dropped):", code_without_classes(tool) == code_without_classes(copied))
    print("rd_sweep's code outside CLASSES equals the tool's (docstring dropped):", code_without_classes(rd) == code_without_classes(tool))


if __name__ == "__main__":
    main()
