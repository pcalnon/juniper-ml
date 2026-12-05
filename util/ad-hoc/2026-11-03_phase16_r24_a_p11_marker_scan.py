# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: read detect-private-key's marker list from pre-commit's cached hook (read-only, by ast), and
report, for each file under the given roots, whether it holds any marker whole. Prints only counts and file names,
never a marker.

Usage: python3 p11_marker_scan.py <cached detect_private_key.py> <root or file> [...]
"""

import ast
import sys
from pathlib import Path


def markers(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "BLACKLIST" for t in node.targets):
            return [elt.value for elt in node.value.elts]
    raise SystemExit("no BLACKLIST")


def main():
    ms = markers(sys.argv[1])
    print(f"{len(ms)} markers")
    files = []
    for arg in sys.argv[2:]:
        p = Path(arg)
        files += sorted(q for q in p.rglob("*") if q.is_file()) if p.is_dir() else [p]
    hits = 0
    for f in files:
        data = f.read_bytes()
        found = [i for i, m in enumerate(ms) if m in data]
        if found:
            hits += 1
            print(f"HIT {f}: marker indexes {found}")
    print(f"{len(files)} files scanned; {hits} with a whole marker")


if __name__ == "__main__":
    main()
