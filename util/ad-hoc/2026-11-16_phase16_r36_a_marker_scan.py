# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'marker_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: does any file hold one of detect-private-key's markers whole?

Usage: python3 -B marker_scan.py <cached detect_private_key.py> <root> [<root> ...]
Reads the hook's BLACKLIST from the cached source with ast at run time (this file never holds a marker), then checks
every file under the roots for each marker as the hook does (bytes containment). Prints the marker count, the files
scanned and, per marker index, how many files hold it whole, with those files' names; never a marker or a file's text.
Writes nothing.
"""

import ast
import sys
from pathlib import Path


def markers(src):
    tree = ast.parse(Path(src).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "BLACKLIST" for t in node.targets):
            return [ast.literal_eval(e) for e in node.value.elts]
    raise SystemExit("no BLACKLIST")


def main():
    ms = markers(sys.argv[1])
    files = [p for r in sys.argv[2:] for p in sorted(Path(r).rglob("*")) if p.is_file()]
    hits = {k: [] for k in range(len(ms))}
    for f in files:
        data = f.read_bytes()
        for k, m in enumerate(ms):
            if m in data:
                hits[k].append(f.name)
    print(f"{len(ms)} markers; {len(files)} files scanned")
    for k, names in hits.items():
        if names:
            print(f"marker #{k}: {len(names)} file(s): {names[:10]}")
    print(f"files with a whole marker: {len({n for v in hits.values() for n in v})}")


if __name__ == "__main__":
    main()
