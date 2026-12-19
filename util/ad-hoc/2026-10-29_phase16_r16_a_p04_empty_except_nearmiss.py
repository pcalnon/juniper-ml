# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16A (replay and re-derivation of round 15's generated pass, records, probes, the CodeQL fixer's empty-except rule and the G5 tool's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_empty_except_nearmiss.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R16A p04: near-misses for the CodeQL fixer's empty-except rule against the prescreen.

For each case: the prescreen's alerts; for each empty-except alert, what comment_lone_pass does; then the
prescreen on the result (an alert left, or a new one), and a second application (idempotence).

Usage: python3 p04_empty_except_nearmiss.py <codeql_fixes.py> <prescreen.py> <workdir>
"""

import importlib.util
import sys
from pathlib import Path


def load(name, p):
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


fx = load("fx", sys.argv[1])
ps = load("ps", sys.argv[2])
wd = Path(sys.argv[3])
wd.mkdir(parents=True, exist_ok=True)

CASES = {
    "own_line": "try:\n    x = 1\nexcept OSError:\n    pass\n",
    "same_line": "try:\n    x = 1\nexcept OSError: pass\n",
    "pass_trailing_comment": "try:\n    x = 1\nexcept OSError:\n    pass  # why\n",
    "except_line_comment": "try:\n    x = 1\nexcept OSError:  # why\n    pass\n",
    "docstring_and_pass": "try:\n    x = 1\nexcept OSError:\n    \"\"\"ignored\"\"\"\n    pass\n",
    "nested_handler": "try:\n    x = 1\nexcept OSError:\n    try:\n        y = 2\n    except KeyError:\n        pass\n",
    "try_in_with": "import contextlib\nwith contextlib.suppress(ValueError):\n    try:\n        x = 1\n    except OSError:\n        pass\n",
    "except_star": "try:\n    x = 1\nexcept* OSError:\n    pass\n",
    "ellipsis_body": "try:\n    x = 1\nexcept OSError:\n    ...\n",
    "blank_line_before_pass": "try:\n    x = 1\nexcept OSError:\n\n    pass\n",
    "multiline_except_clause": "try:\n    x = 1\nexcept (OSError,\n        KeyError):\n    pass\n",
    "multiline_clause_pass_same": "try:\n    x = 1\nexcept (OSError,\n        KeyError): pass\n",
    "pass_semicolon": "try:\n    x = 1\nexcept OSError:\n    pass;\n",
    "two_pass": "try:\n    x = 1\nexcept OSError:\n    pass\n    pass\n",
    "as_name": "try:\n    x = 1\nexcept OSError as _e:\n    pass\n",
    "hash_in_string_clause": "try:\n    x = 1\nexcept getattr(__builtins__, 'OSError', OSError):  \n    pass\n",
    "crlf": "try:\r\n    x = 1\r\nexcept OSError:\r\n    pass\r\n",
    "tab_indent": "try:\n\tx = 1\nexcept OSError:\n\tpass\n",
    "two_handlers": "try:\n    x = 1\nexcept OSError:\n    pass\nexcept KeyError:\n    pass\n",
    "else_finally": "try:\n    x = 1\nexcept OSError:\n    pass\nelse:\n    pass\nfinally:\n    pass\n",
    "line_continuation": "try:\n    x = 1\nexcept \\\n        OSError:\n    pass\n",
}

for name, src in CASES.items():
    f = wd / f"{name}.py"
    f.write_bytes(src.encode())
    try:
        found = ps._scan(f)
    except SyntaxError as e:
        print(f"{name:28s} SYNTAX {e}")
        continue
    ee = [a for a in found if a[1] == "empty-except"]
    other = [a for a in found if a[1] != "empty-except"]
    if not ee:
        print(f"{name:28s} prescreen: no empty-except; other={[(a[0], a[1]) for a in other]}")
        continue
    lines = f.read_bytes().decode().split("\n")
    res = []
    for ln, _r, _m in sorted(ee, key=lambda a: -a[0]):
        try:
            fx.comment_lone_pass(lines, ln - 1)
            res.append(f"L{ln}:fixed")
        except ValueError as e:
            res.append(f"L{ln}:REFUSED({e})")
    g = wd / f"{name}.fixed.py"
    g.write_bytes("\n".join(lines).encode())
    try:
        after = ps._scan(g)
        compile(g.read_bytes(), str(g), "exec")
        ok = "compiles"
    except SyntaxError as e:
        after, ok = [], f"SYNTAX {e}"
    left = [(a[0], a[1]) for a in after if a[1] == "empty-except"]
    # idempotence: apply again to the fixed lines at each original alert
    again = []
    lines2 = g.read_bytes().decode().split("\n")
    for ln, _r, _m in ee:
        try:
            fx.comment_lone_pass(lines2, ln - 1)
            again.append(f"L{ln}:CHANGED-AGAIN")
        except ValueError:
            again.append(f"L{ln}:refused-again")
    crlf = "CRLF-lost" if b"\r\n" in f.read_bytes() and g.read_bytes().count(b"\r\n") != f.read_bytes().count(b"\r\n") else ""
    print(f"{name:28s} alerts={[a[0] for a in ee]} {res} -> {ok}; empty-except left {left}; other {[(a[0], a[1]) for a in other]}; again {again} {crlf}")
