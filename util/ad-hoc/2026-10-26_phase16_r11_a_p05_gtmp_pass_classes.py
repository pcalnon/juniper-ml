#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_gtmp_pass_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 05: where each G-TMP line of every round pass sits (docstring, a string of its list of
substitutions, a comment, or other code), at 6a098df8, for both the 2026-10-10 Phase 12 passes and Phase 16's.

The list of substitutions is found as the module-level assignment whose value is a list of tuples of strings
(whatever its name), so the 2026-10-10 passes are classed as Phase 16's are.
"""

import ast
import re
import sys
import tarfile
import tokenize
import io
from pathlib import Path

HERE = Path(__file__).resolve().parent
NS = {"__name__": "c"}
exec(compile((HERE / "dl2360" / "tmp_path_literal_check.py.txt").read_text(encoding="utf-8"), "c.py", "exec"), NS)
literal_lines = NS["literal_lines"]
PASS_RE = re.compile(r"^util/ad-hoc/2026-10-(10_phase12|2[56]_phase16)_ledger_round(\d+)_corrections\.py$")


def classify(data):
    src = data.decode("utf-8")
    tree = ast.parse(src)
    doc = None
    b0 = tree.body[0] if tree.body else None
    if isinstance(b0, ast.Expr) and isinstance(b0.value, ast.Constant) and isinstance(b0.value.value, str):
        doc = (b0.lineno, b0.end_lineno)
    lists = []
    names = []
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and isinstance(node.value, (ast.List, ast.Tuple)):
            elts = node.value.elts
            if elts and all(isinstance(e, ast.Tuple) for e in elts):
                tgt = node.targets[0] if isinstance(node, ast.Assign) else node.target
                names.append(getattr(tgt, "id", "?"))
                for sub in ast.walk(node.value):
                    if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                        lists.append((sub.lineno, sub.end_lineno))
    comments = set()
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT:
            comments.add(tok.start[0])
    out = []
    for number, text in literal_lines(data):
        if doc and doc[0] <= number <= doc[1]:
            cls = "doc"
        elif any(a <= number <= b for a, b in lists):
            cls = "subs"
        elif number in comments:
            cls = "comment"
        else:
            cls = "other"
        out.append((number, cls, text[:90]))
    return names, out


def main():
    with tarfile.open(HERE / "tars" / "scope_6a098df8.tar") as tf:
        files = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile() and PASS_RE.match(m.name)}
    tot = {}
    for name in sorted(files):
        names, out = classify(files[name])
        if not out:
            continue
        c = {}
        for _n, cls, _t in out:
            c[cls] = c.get(cls, 0) + 1
            tot[cls] = tot.get(cls, 0) + 1
        print(f"{name.rsplit('/', 1)[-1]:55s} lists={names} {c}")
        if "phase12" in name or "round10" in name:
            for n, cls, t in out:
                if cls != "subs" or "phase12" in name:
                    print(f"     :{n} {cls}: {t}")
    print("TOTAL", tot, "=", sum(tot.values()), "in", sum(1 for n in files if literal_lines(files[n])), "of", len(files), "pass files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
