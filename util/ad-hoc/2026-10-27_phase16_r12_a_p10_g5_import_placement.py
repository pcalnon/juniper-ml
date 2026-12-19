#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_g5_import_placement.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p10: where the G5 rewrite tool put its ``from pathlib import Path`` in every file it rewrote.

For every ``util/ad-hoc/*.py`` at 4dcd0cd7 (tars/adhoc_4dcd.tar) holding the tool's marker line, reports whether the
tool's added import line sits inside a string token (tokenize), whether ``Path`` is bound at module level (an
``import`` / ``from … import`` statement in the module body, by ast), and whether ``Path`` is used in the module. A
file that uses ``Path`` without a module-level binding raises NameError where it uses it. Prints names and counts only.

Usage: python3 p10_g5_import_placement.py
"""

import ast
import importlib.util
import io
import sys
import tarfile
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


G5 = load("g5_real10", HERE / "tools" / "real" / "2026-10-24_phase16_home_path_literal_rewrite.py")


def main():
    with tarfile.open(HERE / "tars" / "adhoc_4dcd.tar") as tf:
        files = {Path(m.name).name: tf.extractfile(m).read().decode("utf-8") for m in tf.getmembers() if m.isfile() and m.name.endswith(".py")}
    marked = {n: t for n, t in files.items() if G5.MARKER in t}
    added_in = {n: t for n, t in marked.items() if G5.ADDED in t}
    print(f"files with the G5 marker: {len(marked)}; with the tool's added import: {len(added_in)}")
    bad = []
    for name, text in sorted(marked.items()):
        tree = ast.parse(text)
        bound = any(isinstance(n, (ast.Import, ast.ImportFrom)) and any((a.asname or a.name) == "Path" for a in n.names) for n in tree.body)
        uses = any(isinstance(n, ast.Name) and n.id == "Path" for n in ast.walk(tree))
        in_string = False
        if G5.ADDED in text:
            line_no = text[: text.index(G5.ADDED)].count("\n") + 1
            for tok in tokenize.generate_tokens(io.StringIO(text).readline):
                if tok.type == tokenize.STRING and tok.start[0] < line_no <= tok.end[0]:
                    in_string = True
                    break
        if in_string or (uses and not bound):
            bad.append((name, f"added import inside a string: {in_string}", f"Path bound at module level: {bound}", f"Path used: {uses}"))
    print(f"files where Path is used without a module-level import, or the import landed in a string: {len(bad)}")
    for b in bad:
        print("   ", *b)
    return 0


if __name__ == "__main__":
    sys.exit(main())
