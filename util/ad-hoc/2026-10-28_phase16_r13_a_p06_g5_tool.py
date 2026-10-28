#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_g5_tool.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 6: the G5 tool at cc2bd0ba (tools/g5_cc2.py): its self-test, the shapes the self-test leaves
out, the rebuild of every file carrying its marker, and two static risks on those files.

1. Runs the tool's own self_test().
2. Feeds rewrite() six shapes: an import inside a string, a module with only a docstring, ``from __future__``
   imports, no import at all, imports inside try/if, imports after code; reports what it does and whether the
   result still binds Path before its first module-level use.
3. For every util/ad-hoc file in adhoc_cc2.tar with a line equal to the tool's MARKER: rewrite(reverse(f)) == f,
   and reverse(f) == the 4dcd0cd7 copy's reverse (so the archived text is unchanged by round 12, but for p06).
4. Static risks on those files: a module-level statement that uses ``Path`` before the module-level
   ``from pathlib import Path``; a rewritten line that lies inside a string literal.
"""

import ast
import importlib.util
import io
import tarfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("g5", HERE / "tools" / "g5_cc2.py")
g5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g5)
N = g5.NEEDLE

# 1. the self-test
buf = io.StringIO()
with redirect_stdout(buf):
    rc = g5.self_test()
print("1. self-test rc", rc, "|", buf.getvalue().strip())


def binds_before_use(text):
    """True if, at module level, no statement before the Path import references the name Path."""
    tree = ast.parse(text)
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "pathlib" and any(a.name == "Path" for a in node.names):
            return True
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            # a def's body runs later; its decorators and defaults run now
            pieces = list(node.decorator_list) + (list(node.args.defaults) + list(node.args.kw_defaults) if hasattr(node, "args") else [])
            if any(isinstance(n, ast.Name) and n.id == "Path" for p in pieces if p is not None for n in ast.walk(p)):
                return False
            continue
        if any(isinstance(n, ast.Name) and n.id == "Path" for n in ast.walk(node)):
            return False
    return True


cases = {
    "import inside a string": 'import sys\nB = "' + N + '/x"\nCHILD = r"""\nimport os\n"""\n',
    "only a docstring": '"""Doc."""\nB = "' + N + '/x"\n',
    "__future__ only": 'from __future__ import annotations\nB = "' + N + '/x"\n',
    "__future__ then docstring-less imports": '"""Doc."""\nfrom __future__ import annotations\nimport os\nB = "' + N + '/x"\n',
    "no import": 'B = "' + N + '/x"\nprint(B)\n',
    "imports inside try": 'try:\n    import yaml\nexcept ImportError:\n    yaml = None\nB = "' + N + '/x"\n',
    "plain import then try": 'import os\ntry:\n    import yaml\nexcept ImportError:\n    yaml = None\nB = "' + N + '/x"\n',
    "imports inside if": 'import sys\nif sys.version_info >= (3, 11):\n    import tomllib\nB = "' + N + '/x"\n',
    "import after code (use before it)": 'import sys\nB = "' + N + '/x"\nimport os\nprint(B, os, sys)\n',
    "multi-line from-import last": 'import os\nfrom typing import (\n    Any,\n    Dict,\n)\nB = "' + N + '/x"\n',
    "needle line inside a string": 'import sys\nCHILD = r"""\nBASE = "' + N + '/x"\nprint(BASE)\n"""\n',
    "Path aliased": 'from pathlib import Path as P\nB = "' + N + '/x"\n',
}
print("2. shapes")
for name, src in cases.items():
    try:
        new, ch = g5.rewrite(src)
    except ValueError as e:
        print(f"   {name:40} REFUSED: {e}")
        continue
    ok_rt = g5.reverse(new) == src
    try:
        ok_bind = binds_before_use(new)
        compiles = True
        compile(new, "<case>", "exec")
    except SyntaxError as e:
        compiles, ok_bind = False, None
    # does executing the module's top level raise NameError on Path? (run in a fresh namespace; cases are inert)
    err = None
    if compiles:
        try:
            exec(compile(new, "<case>", "exec"), {"__name__": "case"})
        except NameError as e:
            err = f"NameError: {e}"
        except Exception as e:  # noqa: BLE001 - report only
            err = f"{type(e).__name__}"
    ins = [i + 1 for i, ln in enumerate(new.splitlines(keepends=True)) if ln == g5.ADDED]
    print(f"   {name:40} import at {ins}, compiles={compiles}, Path bound before module-level use={ok_bind}, round trip={ok_rt}, exec={err or 'ok'}")

# 3. rebuild every marker file
files_c, files_4 = {}, {}
for tarname, store in (("adhoc_cc2.tar", files_c), ("adhoc_4d.tar", files_4)):
    with tarfile.open(HERE / tarname) as tf:
        for m in tf.getmembers():
            if m.isfile() and m.name.endswith(".py"):
                store[m.name] = tf.extractfile(m).read().decode("utf-8")
marked = sorted(f for f, t in files_c.items() if g5.MARKER in t.splitlines(keepends=True))
print(f"3. files with a line equal to MARKER at cc2bd0ba: {len(marked)}")
by_date = {}
for f in marked:
    k = f.split("/")[-1][:24]
    by_date[k] = by_date.get(k, 0) + 1
print("   by prefix:", sorted(by_date.items()))
fails, rev_changed = [], []
for f in marked:
    t = files_c[f]
    nt, _ = g5.rewrite(g5.reverse(t))
    if nt != t:
        fails.append(f)
    if f in files_4 and g5.reverse(files_4[f]) != g5.reverse(t):
        rev_changed.append(f)
print(f"   rewrite(reverse(f)) == f: {len(marked) - len(fails)} of {len(marked)}; failures: {fails}")
print(f"   reverse differs from 4dcd0cd7's reverse: {rev_changed}")
changed_marked = [f for f in marked if f in files_4 and files_4[f] != files_c[f]]
print(f"   marker files whose bytes changed in round 12: {changed_marked}")
# the old (line-regex) placement vs the ast placement on the archived texts
# 4. static risks
use_before, in_string = [], []
for f in marked:
    t = files_c[f]
    if not binds_before_use(t):
        use_before.append(f)
    tree = ast.parse(t)
    spans = [(n.lineno, n.end_lineno) for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.end_lineno > n.lineno]
    for i, ln in enumerate(t.splitlines(), 1):
        if g5.REV_STR.match(ln) or g5.REV_PATH.match(ln):
            if any(a < i < b for a, b in spans):
                in_string.append((f, i))
print(f"4. module-level use of Path before its import: {use_before}")
print(f"   rewritten lines inside a multi-line string: {in_string}")
# hand markers and other files quoting the marker text
quoting = sorted(f for f, t in files_c.items() if "for gate G5 (decision D12)" in t and f not in marked)
print(f"   files holding 'for gate G5 (decision D12)' without the exact marker line: {quoting}")
