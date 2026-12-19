# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_precommit_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p12: read pre-commit's cache database read-only for pre-commit-hooks at v6.0.0, read the
``detect-private-key`` hook's marker list from that cached checkout (its source parsed with ``ast``, not imported), and
report which files round 19 added hold any marker whole. Prints the marker count and, per marker, only its length and
whether it was found, never the marker text, and the paths that hold one.

Usage: python3 p12_precommit_markers.py <db.db> <tree root of the frozen files> <path list (files round 19 added)>
"""

import ast
import sqlite3
import sys
from pathlib import Path

db, root, plist = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
rows = con.execute("select repo, ref, path from repos").fetchall()
con.close()
hits = [r for r in rows if r[0].endswith("pre-commit/pre-commit-hooks") and r[1] == "v6.0.0"]
print(f"db rows {len(rows)}; pre-commit-hooks v6.0.0 rows: {[(r[1], Path(r[2]).name) for r in hits]}")
src = Path(hits[0][2]) / "pre_commit_hooks" / "detect_private_key.py"
tree = ast.parse(src.read_text(encoding="utf-8"))
markers = None
for node in ast.walk(tree):
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "BLACKLIST" for t in node.targets):
        markers = [ast.literal_eval(e) for e in node.value.elts]
print(f"markers in {src.parent.parent.name}/{src.parent.name}/{src.name}: {len(markers)}; lengths {[len(m) for m in markers]}")
paths = [p for p in plist.read_text(encoding="utf-8").split("\n") if p]
found = {}
for p in paths:
    f = root / p
    if not f.is_file():
        continue
    data = f.read_bytes()
    for i, m in enumerate(markers):
        if m in data:
            found.setdefault(p, []).append(i)
print(f"files checked {len(paths)}; files holding a whole marker: {len(found)}")
for p, idx in found.items():
    print(f"  {p}: marker indices {idx}")
