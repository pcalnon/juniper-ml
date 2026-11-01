# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_private_key_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 03: does any of round 21's 63 paths hold one of pre-commit-hooks' detect-private-key markers
whole?

The markers are read at run time from the cached hook (its module-level list of byte strings), by AST, so this file
never holds one; only their count and, per file, the count of markers found are printed.

Usage: python3 p03_private_key_markers.py <cached detect_private_key.py> <tree root> <out file>
"""

import ast
import sys
from pathlib import Path


def markers(hook):
    tree = ast.parse(Path(hook).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, (ast.List, ast.Tuple)):
            vals = [e.value for e in node.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, bytes)]
            if vals:
                return [t.id for t in node.targets if isinstance(t, ast.Name)], vals
    raise SystemExit("no byte-string list found")


def main():
    hook, root, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    names, ms = markers(hook)
    out = [f"marker list {names}: {len(ms)} markers"]
    files = sorted(p for p in root.rglob("*") if p.is_file())
    hits = 0
    for p in files:
        data = p.read_bytes()
        n = sum(1 for m in ms if m in data)
        if n:
            hits += 1
            out.append(f"HIT {p.relative_to(root)}: {n} marker(s)")
    out.append(f"{len(files)} files scanned, {hits} with a whole marker")
    out_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
