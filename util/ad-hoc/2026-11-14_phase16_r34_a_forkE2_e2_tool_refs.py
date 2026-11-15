#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_tool_refs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed; 1 empty except commented.
"""Fork E2 of Lane 16P-R34A: the static reference graph among round 33's lane-o scripts.

usage: e2_tool_refs.py <tmp/phase16-round33>
For each script in o/ (74 .py and the gate script) lists which other o/ scripts' names its text holds outside its
module docstring and comments (a run, an import, a path it loads), and, for the fork's probes in orch/fork_rd/, which
o/ names they hold. Then, given the kept tools-run output (orch/r33_r33_tools_run.txt), classes each NEVER script:
referenced by a RAN script (and by which), referenced only by NEVER scripts, or by none. Prints names only.
"""
import ast
import io
import os
import re
import sys
import tokenize


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


r33 = sys.argv[1]
odir = os.path.join(r33, "o")
names = sorted(f for f in os.listdir(odir) if f.endswith(".py") or f.endswith(".bash"))


def code_text(path):
    """A script's text without comments and without its module docstring (bash: without comment lines)."""
    src = _p16_read(path, encoding="utf-8")
    if path.endswith(".bash"):
        return "\n".join(ln for ln in src.split("\n") if not ln.lstrip().startswith("#"))
    out = []
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    except tokenize.TokenError:
        return src
    doc = None
    try:
        tree = ast.parse(src)
        if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(getattr(tree.body[0], "value", None), ast.Constant) and isinstance(tree.body[0].value.value, str):
            doc = (tree.body[0].lineno, tree.body[0].end_lineno)
    except SyntaxError:
        pass  # deliberately ignored
    for t in toks:
        if t.type == tokenize.COMMENT:
            continue
        if doc and t.type == tokenize.STRING and doc[0] <= t.start[0] <= doc[1]:
            continue
        out.append(t.string)
    return " ".join(out)


refs = {}
for n in names:
    text = code_text(os.path.join(odir, n))
    found = set()
    for m in names:
        if m == n:
            continue
        stem = os.path.splitext(m)[0]
        if re.search(r"(?<![A-Za-z0-9_])" + re.escape(stem) + r"(?![A-Za-z0-9_])", text):
            found.add(m)
    refs[n] = found
status = {}
for ln in _p16_lines(os.path.join(r33, "orch", "r33_r33_tools_run.txt"), encoding="utf-8"):
    m = re.match(r"^(RAN|NEVER)\s+(\S+)", ln)
    if m:
        status[m.group(2)] = m.group(1)
print(f"scripts: {len(names)}; RAN {sum(1 for v in status.values() if v == 'RAN')}; NEVER {sum(1 for v in status.values() if v == 'NEVER')}")
rd = os.path.join(r33, "orch", "fork_rd")
rdrefs = {}
for f in sorted(os.listdir(rd)):
    if f.endswith(".py"):
        text = code_text(os.path.join(rd, f))
        hit = sorted(m for m in names if re.search(r"(?<![A-Za-z0-9_])" + re.escape(os.path.splitext(m)[0]) + r"(?![A-Za-z0-9_])", text))
        if hit:
            rdrefs[f] = hit
print("fork_rd probes naming an o/ script:", rdrefs)
by = {n: sorted(k for k, v in refs.items() if n in v) for n in names}
for n in names:
    if status.get(n) != "NEVER" or n.startswith("r33_rd_"):
        continue
    callers = by[n]
    ran = [c for c in callers if status.get(c) == "RAN"]
    rdc = [f for f, hit in rdrefs.items() if n in hit]
    cls = "referenced by a RAN script" if ran else ("referenced only by NEVER scripts" if callers else ("referenced by a fork_rd probe only" if rdc else "referenced by none"))
    print(f"NEVER {n}: {cls}; by RAN {ran}; by NEVER {[c for c in callers if status.get(c) != 'RAN']}; by fork_rd {rdc}")
