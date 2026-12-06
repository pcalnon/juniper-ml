#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/cq_inventory.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): sys.
"""Lane 16P-R2A (fork g5cq): inventory of the CodeQL fixes in the 55 archived round-1 probes at 486e05ba.

- per lane counts; compile each; header amendment line totals (open / import / global);
- every line that calls a _p16_* helper (outside the helper defs), printed for reading;
- the helper block's position vs every module-level use of a helper (NameError at import otherwise);
- a with-statement over a helper (a list/int has no __enter__);
- module-level names with a leading underscore whose un-prefixed name is read anywhere (a rename that broke a read);
- globals()/vars()/eval/exec/__dict__ use in files whose header records a renamed global.
"""
import ast
import re
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
AD = BASE / "t486" / "util" / "ad-hoc"
files = sorted(AD.glob("2026-10-24_phase16_r1_*.py"))
print("files:", len(files), {k: sum(1 for f in files if f.name.startswith(f"2026-10-24_phase16_r1_{k}_")) for k in "abc"})
HDR = re.compile(r"^# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes\.py: (\d+) open\(\) closed, (\d+) unused import\(s\), (\d+) unread global\(s\) renamed\.$")
tot = [0, 0, 0]
fixed_files = []
compile_fail = []
for f in files:
    src = f.read_text(encoding="utf-8")
    try:
        compile(src, str(f), "exec")
    except SyntaxError as e:
        compile_fail.append((f.name, str(e)))
    for ln in src.split("\n")[:12]:
        m = HDR.match(ln)
        if m:
            c = tuple(int(x) for x in m.groups())
            for i in range(3):
                tot[i] += c[i]
            fixed_files.append((f.name, c))
print("compile failures:", compile_fail)
print("files with a CodeQL header line:", len(fixed_files), "totals open/import/global:", tot, "sum", sum(tot))
for n, c in fixed_files:
    print("  ", n, c)

print("\n=== every helper call line (outside the helper defs) ===")
helper_def = re.compile(r"^def _p16_(read|lines|write)\(")
calls = 0
problems = []
for f in files:
    src = f.read_text(encoding="utf-8")
    lines = src.split("\n")
    in_def = False
    for i, ln in enumerate(lines, 1):
        if helper_def.match(ln):
            in_def = True
            continue
        if in_def:
            if ln.startswith("    ") or ln == "":
                if ln == "":
                    in_def = False
                continue
            in_def = False
        if "_p16_" in ln and not ln.startswith("# "):
            calls += ln.count("_p16_read(") + ln.count("_p16_lines(") + ln.count("_p16_write(")
            print(f"{f.name}:{i}: {ln.strip()[:230]}")
            if re.search(r"\bwith\s+_p16_", ln) or re.search(r",\s*_p16_\w+\([^)]*\)\s+as\s", ln):
                problems.append((f.name, i, "with over a helper"))
            if re.search(r"_p16_lines\([^)]*[\"'](w|a|x|wb|ab|w\+|r\+)[\"']", ln):
                problems.append((f.name, i, "_p16_lines with a write mode"))
            if re.search(r"_p16_lines\([^()]*(\([^()]*\))*[^()]*\)\.(read|readline|readlines|seek|tell|close|write|fileno)\b", ln):
                problems.append((f.name, i, "file method on _p16_lines result"))
            if re.search(r"next\(\s*_p16_lines\(", ln):
                problems.append((f.name, i, "next() over a list"))
print("helper call sites:", calls)

print("\n=== AST: helper definitions vs module-level uses; variables bound to _p16_lines then used as a file ===")
for f in files:
    src = f.read_text(encoding="utf-8")
    tree = ast.parse(src)
    defs = {n.name: n.lineno for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("_p16_")}
    for stmt in tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for sub in ast.walk(stmt):
            if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id.startswith("_p16_"):
                if sub.func.id not in defs:
                    problems.append((f.name, sub.lineno, f"{sub.func.id} used but not defined"))
                elif stmt.lineno < defs[sub.func.id]:
                    # a module-level statement executes at import: it must follow the def
                    # (unless the statement is the `if __name__ == "__main__":` block, which runs last anyway: still ordered)
                    problems.append((f.name, sub.lineno, f"{sub.func.id} used at module level before its def at {defs[sub.func.id]}"))
    # name = _p16_lines(...) then name.<filemethod> or next(name)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id == "_p16_lines":
            for t in node.targets:
                if isinstance(t, ast.Name):
                    nm = t.id
                    for sub in ast.walk(tree):
                        if isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Name) and sub.value.id == nm and sub.attr in ("read", "readline", "readlines", "seek", "tell", "close", "write", "fileno", "buffer", "name", "mode"):
                            problems.append((f.name, sub.lineno, f"{nm}.{sub.attr} on a _p16_lines result"))
                        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == "next" and sub.args and isinstance(sub.args[0], ast.Name) and sub.args[0].id == nm:
                            problems.append((f.name, sub.lineno, f"next({nm}) on a list"))
        # _p16_lines(...) passed straight into a reader that needs a file object
        if isinstance(node, ast.Call):
            fn = ast.unparse(node.func)
            for a in node.args:
                if isinstance(a, ast.Call) and isinstance(a.func, ast.Name) and a.func.id == "_p16_lines" and fn in ("json.load", "yaml.safe_load", "yaml.load", "pickle.load", "tomllib.load", "np.load", "numpy.load", "print", "hashlib.file_digest", "shutil.copyfileobj"):
                    problems.append((f.name, node.lineno, f"{fn}(_p16_lines(...))"))
            for kw in node.keywords:
                if isinstance(kw.value, ast.Call) and isinstance(kw.value.func, ast.Name) and kw.value.func.id.startswith("_p16_"):
                    problems.append((f.name, node.lineno, f"{fn}({kw.arg}=_p16_...)"))
    # underscore-renamed module globals whose plain name is read
    reads = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name) and t.id.startswith("_") and not t.id.startswith("__") and t.id[1:] in reads:
                    problems.append((f.name, stmt.lineno, f"renamed {t.id} but {t.id[1:]} is read"))
    if re.search(r"\b(globals|vars|locals|eval|exec)\(|__dict__", src):
        for i, ln in enumerate(src.split("\n"), 1):
            if re.search(r"\b(globals|vars|locals|eval|exec)\(|__dict__", ln):
                print(f"  dynamic-name use {f.name}:{i}: {ln.strip()[:160]}")
print("problems:", len(problems))
for p in problems:
    print("  ", p)
