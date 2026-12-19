#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/reconstruct.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): subprocess.
"""Lane 16P-R2A (fork g5cq): reconstruct the 26 CodeQL-fixed round-1 probes' pre-fix text by inverting the fixer.

Inversion of util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py (486e05ba):
  - drop the header line '# CodeQL fixes by ...';
  - drop the helper block ('', '', '# Helpers added by ...', then each helper's 3 lines + '');
  - json.loads(_p16_read(A)) -> json.load(open(A)); _p16_read(A) -> open(A).read(); _p16_lines(A) -> open(A);
    _p16_write(B, A) -> open(A).write(B);
  - '_name =' -> 'name =' for the module-level bindings the header counts as renamed (found as module-level
    single-underscore names that are never read);
  - an unused import cannot be restored (the fixer keeps no record of which name it dropped): such files are
    reconstructed except for that line and marked PARTIAL.
Then the reconstruction is checked by running the fixer's own fix_file() on it with the prescreen's alerts: the
result must equal the 486e05ba file byte for byte (FULL), and the prescreen's alert counts on it must equal the
header's counts.
Writes <g5cq>/orig/<name> for each reconstruction.
"""
import ast
import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
AD = BASE / "t486" / "util" / "ad-hoc"
OUT = BASE / "orig"
OUT.mkdir(exist_ok=True)
spec = importlib.util.spec_from_file_location("cqfix", BASE / "2026-10-24_phase16_probes_codeql_fixes.py")
fx = importlib.util.module_from_spec(spec)
sys.modules["cqfix"] = fx
spec.loader.exec_module(fx)
assert fx.PRESCREEN.exists(), fx.PRESCREEN

HDR = re.compile(r"^# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes\.py: (\d+) open\(\) closed, (\d+) unused import\(s\), (\d+) unread global\(s\) renamed\.$")
HELPER_COMMENT = "# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block."


def top_comma(s):
    depth, q, j = 0, None, 0
    while j < len(s):
        c = s[j]
        if q:
            if c == "\\":
                j += 2
                continue
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            return j
        j += 1
    raise ValueError("no top-level comma")


def invert_line(line):
    while True:
        m = re.search(r"json\.loads\(_p16_read\(", line)
        if m:
            lp = m.end() - 1
            rp = fx.close_paren(line, lp)
            if line[rp + 1] != ")":
                raise ValueError("json.loads(_p16_read(...) not closed at once")
            args = line[lp + 1:rp]
            line = line[:m.start()] + f"json.load(open({args}))" + line[rp + 2:]
            continue
        m = re.search(r"_p16_(read|lines|write)\(", line)
        if not m:
            return line
        kind = m.group(1)
        lp = m.end() - 1
        rp = fx.close_paren(line, lp)
        args = line[lp + 1:rp]
        if kind == "read":
            new = f"open({args}).read()"
        elif kind == "lines":
            new = f"open({args})"
        else:
            k = top_comma(args)
            data, rest = args[:k], args[k + 1:].lstrip(" ")
            new = f"open({rest}).write({data})"
        line = line[:m.start()] + new + line[rp + 1:]


full, partial = 0, []
for f in sorted(AD.glob("2026-10-24_phase16_r1_*.py")):
    text = f.read_text(encoding="utf-8")
    lines = text.split("\n")
    hdr = [(i, HDR.match(ln)) for i, ln in enumerate(lines[:12]) if HDR.match(ln)]
    if not hdr:
        continue
    hi, hm = hdr[0]
    n_open, n_imp, n_glob = (int(x) for x in hm.groups())
    del lines[hi]
    if HELPER_COMMENT in lines:
        k = lines.index(HELPER_COMMENT)
        assert lines[k - 1] == "" and lines[k - 2] == "", f.name
        j = k + 1
        names = []
        while j < len(lines) and lines[j].startswith("def _p16_"):
            name = lines[j][4:lines[j].index("(")]
            want = fx.HELPERS[name].rstrip("\n").split("\n")
            assert lines[j:j + len(want)] == want, (f.name, name)
            assert lines[j + len(want)] == "", (f.name, name)
            names.append(name)
            j += len(want) + 1
        assert names == sorted(names), (f.name, names)
        del lines[k - 2:j]
    lines = [invert_line(ln) if "_p16_" in ln else ln for ln in lines]
    # globals
    if n_glob:
        src_tmp = "\n".join(lines)
        tree = ast.parse(src_tmp)
        reads = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Load, ast.Del))}
        def module_scope_assigns(stmts):
            # the prescreen's module scope: top level plus bodies of module-level for/while/if/with/try
            for st in stmts:
                if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    continue
                if isinstance(st, ast.Assign):
                    yield from st.targets
                for field in ("body", "orelse", "finalbody"):
                    sub = getattr(st, field, None)
                    if isinstance(sub, list) and sub and isinstance(sub[0], ast.stmt):
                        yield from module_scope_assigns(sub)
                for h in getattr(st, "handlers", []) or []:
                    yield from module_scope_assigns(h.body)

        cands = []
        for t in module_scope_assigns(tree.body):
            if isinstance(t, ast.Name) and t.id.startswith("_") and not t.id.startswith("__") and t.id not in reads and t.id[1:] not in reads:
                cands.append((t.lineno, t.id))
        cands = sorted(set(cands))
        if len(cands) != n_glob:
            print("GLOBAL CANDIDATES MISMATCH", f.name, cands, n_glob)
        for ln_no, name in cands[:n_glob]:
            lines[ln_no - 1] = re.sub(rf"^(\s*){name}(\s*=)", rf"\1{name[1:]}\2", lines[ln_no - 1], count=1)
    orig = "\n".join(lines)
    (OUT / f.name).write_text(orig, encoding="utf-8")
    # check: the fixer on the reconstruction reproduces the archived file
    alerts = fx.prescreen([OUT / f.name])
    c = Counter(a[2] for a in alerts)
    counts_ok = (c.get("open-not-closed", 0), c.get("unused-import", 0), c.get("unused-global", 0)) == (n_open, 0, n_glob) and set(c) <= {"open-not-closed", "unused-global"}
    try:
        refixed = fx.fix_file(OUT / f.name, alerts)
    except ValueError as e:
        refixed = f"REFUSED {e}"
    if n_imp:
        # the dropped import line cannot be restored: compare with the header's import count adjusted
        partial.append(f.name)
        same_but_header = isinstance(refixed, str) and refixed.replace(f"{n_open} open() closed, 0 unused import(s)", f"{n_open} open() closed, {n_imp} unused import(s)") == text
        print(f"PARTIAL {f.name}: header {n_open}/{n_imp}/{n_glob}; prescreen on reconstruction {dict(c)}; fixer re-applied equals archive (modulo the import count): {same_but_header}")
        continue
    ok = refixed == text
    full += ok
    print(f"{'FULL   ' if ok and counts_ok else 'MISMATCH'} {f.name}: header {n_open}/{n_imp}/{n_glob}; prescreen on reconstruction {dict(c)}; refix==archive {ok}")
print("full round trips:", full, "partial (an unused import not restorable):", len(partial))
