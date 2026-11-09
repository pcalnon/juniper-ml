# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Scan files for any whole marker of pre-commit-hooks' detect_private_key.py (read from its cached copy by ast, never
printed). Prints the marker count and, per file with a hit, the file name and how many markers it holds whole.

Usage: python3 -B marker_scan.py <detect_private_key.py> <names file> <root> [<root> ...]
  Each name in <names file> is looked up under each root in turn (first found wins).
"""

import ast
import sys
from pathlib import Path


def markers(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "BLACKLIST" for t in node.targets):
            return [elt.value for elt in node.value.elts]
    raise SystemExit("no BLACKLIST in the hook")


def main():
    hook, names, roots = sys.argv[1], Path(sys.argv[2]), [Path(r) for r in sys.argv[3:]]
    ms = markers(hook)
    print(f"{len(ms)} markers, all bytes: {all(isinstance(m, bytes) for m in ms)}")
    scanned = missing = hits = 0
    for name in names.read_text(encoding="utf-8").split():
        p = next((r / name for r in roots if (r / name).is_file()), None)
        if p is None:
            missing += 1
            print("MISSING", name)
            continue
        data = p.read_bytes()
        scanned += 1
        n = sum(1 for m in ms if m in data)
        if n:
            hits += 1
            print(f"HIT {name}: {n} marker(s) whole")
    print(f"scanned {scanned}, missing {missing}, files with a whole marker {hits}")


if __name__ == "__main__":
    main()
