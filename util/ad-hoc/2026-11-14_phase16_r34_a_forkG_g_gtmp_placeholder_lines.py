#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_gtmp_placeholder_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: among the branch's files that main's G-TMP checker counts (the PR's paths in scope), how
many literal lines match ONLY after a placeholder root (every match preceded by '>', as in '<fillroot>/tmp/...'),
that is, name a scratch root's own tmp/ and no system temp directory. PATTERN, PRAGMA, SCOPE_DIRS and SCOPE_SUFFIXES
are read by ast from the lane's copy of main's checker at 187e3258; the checker is not run.

usage: g_gtmp_placeholder_lines.py <main's checker copy> <ref root> <PR path list>
Prints counts and the files whose every literal line is of that kind (names and counts only).
"""
import ast
import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text(encoding="utf-8")
root, paths = Path(sys.argv[2]), Path(sys.argv[3]).read_text(encoding="utf-8").split("\n")
vals = {}
for node in ast.parse(src).body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        name = node.targets[0].id
        if name == "PATTERN":
            vals[name] = re.compile(ast.literal_eval(node.value.args[0]))
        elif name in ("PRAGMA", "SCOPE_DIRS", "SCOPE_SUFFIXES"):
            vals[name] = ast.literal_eval(node.value)
pat, pragma = vals["PATTERN"], vals["PRAGMA"]
files = lines = ph_lines = 0
only_ph = []
for p in paths:
    if not p or not p.endswith(tuple(vals["SCOPE_SUFFIXES"])) or p.split("/")[0] not in vals["SCOPE_DIRS"]:
        continue
    f = root / p
    if not f.is_file() or f.is_symlink():
        continue
    n = k = 0
    for ln in f.read_text(encoding="utf-8", errors="replace").split("\n"):
        ms = list(pat.finditer(ln))
        if not ms or pragma in ln:
            continue
        n += 1
        if all(m.start() > 0 and ln[m.start() - 1] == ">" for m in ms):
            k += 1
    if n:
        files += 1
        lines += n
        ph_lines += k
        if k == n:
            only_ph.append((p, n))
print(f"{root}: files with literal lines {files}, literal lines {lines}; lines matching only after a placeholder root ('>/tmp'): {ph_lines}")
print(f"files whose EVERY literal line is of that kind: {len(only_ph)} ({sum(n for _p, n in only_ph)} lines)")
for p, n in only_ph:
    print(f"   {n}  {p}")
