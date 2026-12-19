#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/g5_textual_uses.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): how the 77 G5-rewritten constants are used — as filesystem paths, or as TEXT
(str.replace / in / startswith / split / regex / comparison), where a dropped trailing '/' or a target probe whose
literal was itself rewritten could change the result. Also re-runs r8_a_pair_r7's textual patch on the r7 probe
text at 3050eaec (as the lane ran it) with both the literal and the rewritten OLD_T/NEW_T."""
import ast
import re
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
seventy = [line.split("\t", 1)[1] for line in (BASE / "namestatus.txt").read_text().splitlines() if "2026-10-10_phase12_r" in line]
for rel in seventy:
    src = (BASE / "t486" / rel).read_text(encoding="utf-8")
    tree = ast.parse(src)
    names = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and "Path.home()" in ast.unparse(node.value):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    names.add(t.id)
    uses = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("replace", "startswith", "endswith", "split", "find", "index", "count", "removeprefix", "removesuffix"):
            seg = ast.unparse(node)
            if any(re.search(rf"\b{n}\b", seg) for n in names):
                uses.append((node.lineno, seg[:140]))
        if isinstance(node, ast.Compare):
            seg = ast.unparse(node)
            if any(re.search(rf"\b{n}\b", seg) for n in names) and any(isinstance(o, (ast.In, ast.NotIn, ast.Eq, ast.NotEq)) for o in node.ops):
                uses.append((node.lineno, seg[:140]))
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            seg = ast.unparse(node)
            if any(re.search(rf"\b{n}\s*\+", seg) for n in names):
                uses.append((node.lineno, "concat: " + seg[:130]))
        if isinstance(node, ast.JoinedStr):
            seg = ast.unparse(node)
            if any(re.search(rf"\{{{n}\}}[^/\s'\"]", seg) for n in names):
                uses.append((node.lineno, "fstring: " + seg[:130]))
    if uses:
        print(rel.split("/")[-1], sorted(names))
        for u in sorted(set(uses)):
            print("   ", u)

# r8_a_pair_r7's patch on the r7 probe it patched
r7_old = (BASE / "t3050" / "util/ad-hoc/2026-10-10_phase12_r7_a_cmp_transcripts.py").read_text()
r7_new = (BASE / "t486" / "util/ad-hoc/2026-10-10_phase12_r7_a_cmp_transcripts.py").read_text()
NEEDLE = "/home/" + "pcalnon"
OLD_lit = NEEDLE + "/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/"
NEW_lit = NEEDLE + "/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/"
OLD_rw = str(Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/")
NEW_rw = str(Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/subagents/")
print("OLD_T literal == rewritten:", OLD_lit == OLD_rw, "| literal ends with '/':", OLD_lit.endswith("/"), "| rewritten ends with '/':", OLD_rw.endswith("/"))
for label, text in (("r7 probe as the lane ran it (3050eaec)", r7_old), ("r7 probe after G5 (486e05ba)", r7_new)):
    a = text.replace(OLD_lit, NEW_lit)
    b = text.replace(OLD_rw, NEW_rw)
    print(f"{label}: literal-constant patch changed text: {a != text}; rewritten-constant patch changed text: {b != text}; same result: {a == b}")
