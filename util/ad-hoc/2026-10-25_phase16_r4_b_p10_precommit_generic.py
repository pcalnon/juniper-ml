#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p10_precommit_generic.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-10-25 for the detect-private-key hook: the ten marker literals in KEYS are each split by `+`, so this file never holds one whole; their values are unchanged.
"""Lane 16P-R4B probe 10: the whole-repo pre-commit hooks a PR's changed files meet, re-implemented, on the branch.

The PR's CI runs `pre-commit run --from-ref <base> --to-ref HEAD`. The config's global exclude drops reports/ and
prompts/, and black/isort/flake8/mypy/bandit are scoped to scripts/ and tests/. So the branch files that meet hooks
are util/ad-hoc/* and the ledger (notes/). Checked here, from the tar of those paths at 45f3281f, with no extraction
to disk:
  * trailing-whitespace (--markdown-linebreak-ext=md): any trailing space/tab, except an .md line ending in exactly
    two spaces (a hard break);
  * end-of-file-fixer: a non-empty file must end in exactly one newline;
  * check-ast: every .py parses (this interpreter's grammar);
  * debug-statements: pdb/ipdb/pudb/... imports or breakpoint() calls;
  * detect-private-key: the hook's marker strings;
  * check-case-conflict: two branch paths equal case-insensitively.
"""
import ast
import sys
import tarfile
from pathlib import Path

D = Path(sys.argv[1])
branch = set((D / "branch_names.txt").read_text(encoding="utf-8").split())
KEYS = [b"BEGIN RSA " + b"PRIVATE KEY", b"BEGIN DSA " + b"PRIVATE KEY", b"BEGIN EC " + b"PRIVATE KEY", b"BEGIN OPENSSH " + b"PRIVATE KEY",
        b"BEGIN " + b"PRIVATE KEY", b"PuTTY-User-" + b"Key-File-2", b"BEGIN SSH2 ENCRYPTED " + b"PRIVATE KEY", b"BEGIN PGP " + b"PRIVATE KEY BLOCK",
        b"BEGIN ENCRYPTED " + b"PRIVATE KEY", b"BEGIN OpenVPN " + b"Static key V1"]
DEBUG = {"pdb", "ipdb", "pudb", "q", "rdb", "rpdb", "wdb", "pydevd_pycharm", "ptvsd", "debugpy"}
problems = {"trailing-ws": [], "eof": [], "ast": [], "debug": [], "key": []}
seen = 0
with tarfile.open(D / "freeze/util_notes_45f3.tar") as t:
    for m in t.getmembers():
        if not m.isfile() or m.name not in branch:
            continue
        seen += 1
        data = t.extractfile(m).read()
        is_md = m.name.endswith(".md")
        tw = []
        for i, ln in enumerate(data.split(b"\n"), 1):
            ln = ln.rstrip(b"\r")
            if ln != ln.rstrip(b" \t"):
                if is_md and ln.endswith(b"  ") and not ln.endswith(b"   ") and ln.strip():
                    continue
                tw.append(i)
        if tw:
            problems["trailing-ws"].append((m.name, tw[:5], len(tw)))
        if data and (not data.endswith(b"\n") or data.endswith(b"\n\n")):
            problems["eof"].append(m.name)
        if any(k in data for k in KEYS):
            problems["key"].append(m.name)
        if m.name.endswith(".py"):
            try:
                tree = ast.parse(data)
            except SyntaxError as e:
                problems["ast"].append((m.name, str(e)))
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.Import) and any(a.name.split(".")[0] in DEBUG for a in node.names):
                    problems["debug"].append((m.name, node.lineno))
                elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] in DEBUG:
                    problems["debug"].append((m.name, node.lineno))
                elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "breakpoint":
                    problems["debug"].append((m.name, node.lineno))
lower = {}
for p in branch:
    lower.setdefault(p.lower(), []).append(p)
case = [v for v in lower.values() if len(v) > 1]
in_scope = sorted(p for p in branch if not p.startswith(("reports/", "prompts/")))
print("branch files in hook scope:", len(in_scope), " read from the tar:", seen)
for k, v in problems.items():
    print(f"{k}: {len(v)}")
    for x in v[:10]:
        print("   ", x)
print("case conflicts:", case)
