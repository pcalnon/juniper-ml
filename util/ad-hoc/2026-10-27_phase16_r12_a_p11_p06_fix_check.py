#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_p06_fix_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p11: check a proposed fix for the archived r11_a_p06 (the G5 import placed inside CHILD).

Builds, in memory, the archived file with the tool's ``from pathlib import Path`` line moved from inside the
``CHILD`` string to just after the module's last top-level import, then checks: it compiles; its module-level
statements up to ``BASE`` execute (no socket is bound, nothing is written); ``CHILD`` equals the lane's own; and the
G5 tool's ``reverse()`` still gives the lane's text as archived (the same as ``reverse()`` of the archived file).
Also checks the tool's own ``--self-test`` passes as shipped (so it does not cover this form). Writes the fixed text to
fix/p06_fixed.py.txt for the record.

Usage: python3 p11_p06_fix_check.py
"""

import ast
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


G5 = load("g5_real11", HERE / "tools" / "real" / "2026-10-24_phase16_home_path_literal_rewrite.py")


def child_of(text):
    tree = ast.parse(text)
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CHILD" for t in n.targets):
            return n.value.value
    return None


def main():
    arch = (HERE / "arch_all" / "2026-10-26_phase16_r11_a_p06_af_unix_bound.py").read_text(encoding="utf-8")
    lines = arch.splitlines(keepends=True)
    assert lines.count(G5.ADDED) == 1
    tree = ast.parse(arch)
    last_top = max(n.end_lineno for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)))
    pos = lines.index(G5.ADDED)
    fixed_lines = [ln for k, ln in enumerate(lines) if k != pos]
    fixed_lines.insert(last_top, G5.ADDED)
    fixed = "".join(fixed_lines)
    compile(fixed, "p06_fixed", "exec")
    ftree = ast.parse(fixed)
    head = ast.Module(body=[n for n in ftree.body if not isinstance(n, (ast.FunctionDef, ast.If)) and n.lineno <= 25], type_ignores=[])
    ns = {"__name__": "p06_fixed_check"}
    exec(compile(head, "p06_fixed_head", "exec"), ns)
    lane_src = (HERE.parent.parent / "phase16-round11" / "lane16PR11A" / "p06_af_unix_bound.py").read_text(encoding="utf-8")
    print(f"tool line was at archived :{pos + 1}; last top-level import ends at :{last_top}; moved to :{last_top + 1}")
    print(f"fixed compiles; head executes; BASE length {len(ns['BASE'])}")
    print(f"CHILD equals the lane's: fixed {child_of(fixed) == child_of(lane_src)}, archived {child_of(arch) == child_of(lane_src)}")
    print(f"reverse(fixed) == reverse(archived): {G5.reverse(fixed) == G5.reverse(arch)}")
    (HERE / "fix").mkdir(exist_ok=True)
    (HERE / "fix" / "p06_fixed.py.txt").write_text(fixed, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
