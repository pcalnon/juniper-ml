#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_ast_placement_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p14: would AST-based placement of the G5 tool's import match its placement in every other file?

For every ``util/ad-hoc/*.py`` at 4dcd0cd7 holding the tool's added ``from pathlib import Path`` line, removes that
line, parses the rest, and compares the line the tool used with ``end_lineno`` of the last ``Import``/``ImportFrom``
in the module body (the proposed fix). Prints the files where they differ.

Usage: python3 p14_ast_placement_check.py
"""

import ast
import importlib.util
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


G5 = load("g5_real14", HERE / "tools" / "real" / "2026-10-24_phase16_home_path_literal_rewrite.py")


def main():
    with tarfile.open(HERE / "tars" / "adhoc_4dcd.tar") as tf:
        files = {Path(m.name).name: tf.extractfile(m).read().decode("utf-8") for m in tf.getmembers() if m.isfile() and m.name.endswith(".py")}
    withadded = {n: t for n, t in files.items() if G5.ADDED in t}
    differ = []
    for name, text in sorted(withadded.items()):
        lines = text.splitlines(keepends=True)
        pos = lines.index(G5.ADDED)
        rest = "".join(lines[:pos] + lines[pos + 1:])
        imports = [n for n in ast.parse(rest).body if isinstance(n, (ast.Import, ast.ImportFrom))]
        proposed = imports[-1].end_lineno if imports else None
        if proposed != pos:
            differ.append((name, pos + 1, (proposed or 0) + 1))
    print(f"files with the added import: {len(withadded)}; placement differs from the AST rule in: {len(differ)}")
    for d in differ:
        print(f"    {d[0]}: tool put it at :{d[1]}, the AST rule would put it at :{d[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
