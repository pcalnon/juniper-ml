#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_marker_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p03: every file in c5bb0300 (extraction ext/c5bb0300) carrying the G5 tool's marker, and a static
NameError check on each.

1. Census: files whose text holds the tool's MARKER line exactly (as a line), versus files that merely mention its
   opening words (grep hits), across the whole tree, not only util/ad-hoc/.
2. For every file holding the MARKER line: ``rewrite(reverse(f)) == f`` with c5bb0300's tool.
3. Static NameError check (what a round trip cannot see): walking the module's top-level statements in order, is
   ``Path`` loaded in code that runs at import time (anything but a function or lambda body) before a top-level
   statement binds it, or does a top-level statement before that binding call a top-level function whose body uses
   ``Path``? Also: is a rewritten line (``str(Path.home())`` / ``Path.home() /``) inside a function whose own body
   assigns ``Path`` (UnboundLocalError)?
"""

import ast
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "ext" / "c5bb0300"
TOOL = ROOT / "util" / "ad-hoc" / "2026-10-24_phase16_home_path_literal_rewrite.py"
spec = importlib.util.spec_from_file_location("g5tool", TOOL)
g5 = importlib.util.module_from_spec(spec)
sys.modules["g5tool"] = g5
spec.loader.exec_module(g5)
OPENING = "Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py"


def import_time_loads(node):
    """Names loaded by ``node`` at the time it executes (function and lambda bodies excluded)."""
    out = []
    stack = [node]
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            stack.extend(n.decorator_list)
            stack.extend(d for d in n.args.defaults + n.args.kw_defaults if d is not None)
            if n.returns is not None:
                stack.append(n.returns)
            continue
        if isinstance(n, ast.Lambda):
            stack.extend(d for d in n.args.defaults + n.args.kw_defaults if d is not None)
            continue
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            out.append((n.id, n.lineno))
        stack.extend(ast.iter_child_nodes(n))
    return out


def binds_path(node):
    for n in ast.walk(node):
        if isinstance(n, ast.ImportFrom) and n.module == "pathlib" and any(a.name == "Path" and a.asname in (None, "Path") for a in n.names):
            return True
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id == "Path":
            return True
    return False


def static_check(text):
    tree = ast.parse(text)
    funcs_using_path = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and any(isinstance(x, ast.Name) and x.id == "Path" for x in ast.walk(n))}
    problems = []
    for stmt in tree.body:
        if binds_path(stmt) and not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            # Bound from here on (a try/if that binds it is taken as binding it).
            break
        for name, ln in import_time_loads(stmt):
            if name == "Path":
                problems.append(f"line {ln}: Path loaded at import time before it is bound")
            elif name in funcs_using_path and isinstance(stmt, (ast.Expr, ast.Assign, ast.AugAssign, ast.AnnAssign, ast.If)):
                problems.append(f"line {ln}: calls {name}(), which uses Path, before Path is bound")
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            stores = any(isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store) and x.id == "Path" for x in ast.walk(fn))
            if stores:
                problems.append(f"function {fn.name} (line {fn.lineno}) assigns Path locally")
    return problems


def main():
    holders, mentions = [], []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or ".git" in p.parts:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if OPENING not in text:
            continue
        rel = p.relative_to(ROOT).as_posix()
        if g5.MARKER in text.splitlines(keepends=True) or (text.splitlines(keepends=True)[:2] and g5.MARKER.rstrip("\n") in [ln.rstrip("\n") for ln in text.splitlines()[:2]]):
            holders.append((rel, p, text))
        else:
            mentions.append(rel)
    print(f"files mentioning the marker's opening words: {len(holders) + len(mentions)}")
    print(f"  holding the MARKER line (first or second line): {len(holders)}")
    for rel in mentions:
        print(f"  mention only: {rel}")
    not_py = [rel for rel, _p, _t in holders if not rel.endswith(".py")]
    outside = [rel for rel, _p, _t in holders if not rel.startswith("util/ad-hoc/")]
    print(f"  holders not .py: {not_py}; holders outside util/ad-hoc/: {outside}")
    same = differ = 0
    flagged = []
    for rel, _p, text in holders:
        try:
            rebuilt, _c = g5.rewrite(g5.reverse(text))
        except ValueError as e:
            differ += 1
            print(f"  REFUSED on rebuild: {rel}: {e}")
            continue
        if rebuilt == text:
            same += 1
        else:
            differ += 1
            print(f"  DIFFERS on rebuild: {rel}")
        probs = static_check(text)
        if probs:
            flagged.append((rel, probs))
    print(f"rebuild exactly: {same}; not: {differ}")
    print(f"static NameError check: {len(flagged)} file(s) flagged")
    for rel, probs in flagged:
        print(f"  {rel}: {probs}")


if __name__ == "__main__":
    main()
