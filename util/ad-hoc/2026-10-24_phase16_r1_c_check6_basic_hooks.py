#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check6_basic_hooks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Approximate the generic pre-commit hooks that reach the changed files outside the global excludes
(reports/ and prompts/ are excluded): end-of-file-fixer, trailing-whitespace, check-ast, debug-statements,
check-added-large-files (500 KB default), detect-private-key, check-merge-conflict. Prints counts per rule."""
import ast
import os
import re


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


D = os.path.dirname(os.path.abspath(__file__))
rules = {}


def hit(rule, p):
    rules.setdefault(rule, []).append(p)


for line in _p16_lines(os.path.join(D, "freeze_namestatus.txt")):
    st, p = line.rstrip("\n").split("\t", 1)
    if p.startswith(("reports/", "prompts/")):
        continue
    data = _p16_read(os.path.join(D, "changed", p), "rb")
    if data and not data.endswith(b"\n"):
        hit("eof-missing-newline", p)
    if data.endswith(b"\n\n"):
        hit("eof-extra-newlines", p)
    text = data.decode("utf-8", "replace")
    ext = os.path.splitext(p)[1]
    tw = [i for i, l in enumerate(text.split("\n"), 1) if l != l.rstrip(" \t")]
    if tw:
        hit("trailing-whitespace", f"{p} ({len(tw)} lines)")
    if len(data) > 500 * 1024:
        hit("large-file>500KB", f"{p} ({len(data)//1024} KB)")
    if re.search(r"^(<<<<<<< |>>>>>>> )", text, re.M):
        hit("merge-conflict-marker", p)
    if re.search(r"BEGIN (RSA |DSA |EC |OPENSSH |PGP )?PRIVATE KEY", text):
        hit("private-key", p)
    if ext == ".py":
        try:
            tree = ast.parse(text)
        except SyntaxError:
            hit("check-ast", p)
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
                if any(m.split(".")[0] in ("pdb", "ipdb", "pudb", "wdb") for m in mods):
                    hit("debug-statements", p)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "breakpoint":
                hit("debug-statements", p)
for k, v in rules.items():
    print(k, len(v))
    for p in v[:10]:
        print("    ", p)
print("rules hit:", len(rules))
