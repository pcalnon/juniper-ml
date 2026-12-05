#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD1/builders_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork D1 (Lane 16P-R34A): compare the archived spec builders of rounds 20 to 33 (4963cb52's util/ad-hoc copies).

For each: (1) its code as an ast dump with the module docstring dropped (comments are not in an ast), (2) its
comments, by tokenize, the archiver's three header lines aside, (3) its text below the module docstring. Prints, for
each consecutive pair, whether the code is equal, whether the comments are equal, and whether everything below the
docstring is byte-equal; and the classes of equal code. Nothing is imported or run.

usage: builders_cmp.py <ref root>
"""
import ast
import hashlib
import io
import re
import sys
import tokenize
from pathlib import Path

root = Path(sys.argv[1]) / "util" / "ad-hoc"
paths = sorted(root.glob("*_phase16_r??_o_r??_spec_build.py"), key=lambda p: int(re.search(r"_r(\d\d)_o_", p.name).group(1)))


def parts(path):
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    assert all(ln.startswith("#") for ln in lines[:3]), path
    body = "\n".join(lines[3:])
    tree = ast.parse(body)
    doc = ast.get_docstring(tree, clean=False)
    first = tree.body[0]
    if isinstance(first, ast.Expr) and isinstance(getattr(first, "value", None), ast.Constant) and isinstance(first.value.value, str):
        end = first.end_lineno
        tree.body = tree.body[1:]
    else:
        end = 0
    code = ast.dump(tree, include_attributes=False)
    comments = [t.string for t in tokenize.generate_tokens(io.StringIO(body).readline) if t.type == tokenize.COMMENT]
    below = "\n".join(body.split("\n")[end:])
    return {"code": hashlib.sha256(code.encode()).hexdigest()[:10], "comments": hashlib.sha256("\n".join(comments).encode()).hexdigest()[:10], "below": hashlib.sha256(below.encode()).hexdigest()[:10], "doc_lines": len((doc or "").split("\n")), "n": int(re.search(r"_r(\d\d)_o_", path.name).group(1))}


info = [parts(p) for p in paths]
for i in info:
    print(f"round {i['n']}: code {i['code']} comments {i['comments']} below-docstring {i['below']} docstring lines {i['doc_lines']}")
print()
for a, b in zip(info, info[1:]):
    print(f"round {a['n']} -> {b['n']}: code equal {a['code'] == b['code']}; comments equal {a['comments'] == b['comments']}; all below the docstring byte-equal {a['below'] == b['below']}")
classes = {}
for i in info:
    classes.setdefault(i["code"], []).append(i["n"])
print("\nequal-code classes:", sorted(classes.values()))
