#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/ast_g5.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): sys.
"""Lane 16P-R2A (fork g5cq): AST checks on the 70 G5-rewritten probes at 486e05ba.

- each compiles;
- `Path` is bound at module level by `from pathlib import Path` (no alias), and that binding statement precedes
  every module-level statement that evaluates `Path.home()` (a NameError at import otherwise);
- the line the rewrite added is a real top-level ImportFrom node (not text inside a string);
- the AST of the 3050eaec original and the 486e05ba copy differ only in the rewritten assignments' values and the
  added import (compare ast.dump with those nodes normalised);
- no probe touches HOME (Path.home() reads $HOME first).
"""
import ast
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
ADDED = "from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py\n"
seventy = [line.split("\t", 1)[1] for line in (BASE / "namestatus.txt").read_text().splitlines() if "2026-10-10_phase12_r" in line]
problems = []
added_ok = 0
pre_ok = 0
for rel in seventy:
    src = (BASE / "t486" / rel).read_text(encoding="utf-8")
    try:
        tree = ast.parse(src, filename=rel)
        compile(src, rel, "exec")
    except SyntaxError as e:
        problems.append((rel, "syntax", str(e)))
        continue
    bind_line = None
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "pathlib" and any(a.name == "Path" and a.asname is None for a in node.names):
            bind_line = node.lineno
            break
        if isinstance(node, ast.ImportFrom) and node.module == "pathlib" and any(a.name == "Path" and a.asname for a in node.names):
            problems.append((rel, "aliased Path import", node.lineno))
    if bind_line is None:
        problems.append((rel, "no top-level unaliased from pathlib import Path"))
        continue
    lines = src.splitlines(keepends=True)
    if ADDED in lines:
        idx = lines.index(ADDED) + 1
        if idx != bind_line:
            problems.append((rel, "ADDED line is not the top-level binding node", idx, bind_line))
        else:
            added_ok += 1
    else:
        pre_ok += 1
    # module-level statements evaluating Path.home() must come after bind_line
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            # decorators/defaults evaluate at def time; check those only
            evals = list(node.decorator_list)
            if not isinstance(node, ast.ClassDef):
                evals += list(node.args.defaults) + [d for d in node.args.kw_defaults if d is not None]
            for e in evals:
                for sub in ast.walk(e):
                    if isinstance(sub, ast.Attribute) and sub.attr == "home" and isinstance(sub.value, ast.Name) and sub.value.id == "Path" and node.lineno < bind_line:
                        problems.append((rel, "Path.home() in def-time expr before binding", node.lineno))
            continue
        for sub in ast.walk(node):
            if isinstance(sub, ast.Attribute) and sub.attr == "home" and isinstance(sub.value, ast.Name) and sub.value.id == "Path":
                if node.lineno < bind_line:
                    problems.append((rel, "module-level Path.home() before binding", node.lineno, bind_line))
    # Path rebound anywhere at module level after binding?
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id == "Path" and isinstance(node.ctx, ast.Store):
            problems.append((rel, "Path rebound", node.lineno))
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name == "Path":
            problems.append((rel, "Path redefined", node.lineno))
    if "HOME" in src:
        for i, ln in enumerate(src.splitlines(), 1):
            if "HOME" in ln:
                problems.append((rel, "mentions HOME", i, ln.strip()[:120]))
    # AST equivalence modulo rewritten nodes
    old = (BASE / "t3050" / rel).read_text(encoding="utf-8")
    t_old = ast.parse(old)
    t_new = ast.parse(src)

    class Norm(ast.NodeTransformer):
        def visit_Assign(self, node):
            v = node.value
            # str(Path.home() / "x")  or  Path.home() / "x"  or  "<needle>/x"  or Path("<needle>/x")  -> marker
            txt = ast.unparse(v)
            if "Path.home()" in txt or "/home/" in txt:
                node.value = ast.Constant(value="<HOMEPATH>")
            return node

    def strip_added(t):
        t.body = [n for n in t.body if not (isinstance(n, ast.ImportFrom) and n.module == "pathlib" and [a.name for a in n.names] == ["Path"] and getattr(n, "_added", False))]
        return t

    # remove the added import from new by line number
    if ADDED in lines:
        ln_added = lines.index(ADDED) + 1
        t_new.body = [n for n in t_new.body if not (isinstance(n, ast.ImportFrom) and n.lineno == ln_added)]
    d_old = ast.dump(Norm().visit(t_old), include_attributes=False)
    d_new = ast.dump(Norm().visit(t_new), include_attributes=False)
    if d_old != d_new:
        problems.append((rel, "AST differs beyond the rewritten assignments"))

print("files:", len(seventy), "ADDED-import bindings ok:", added_ok, "pre-existing bindings:", pre_ok)
print("problems:", len(problems))
for p in problems:
    print("  ", p)
