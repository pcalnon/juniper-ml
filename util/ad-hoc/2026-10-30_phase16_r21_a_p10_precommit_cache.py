# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_precommit_cache.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 10: find pre-commit's cached clone of pre-commit-hooks at a revision (read-only, from its
``db.db``, opened read-only), print the BLACKLIST markers of its detect_private_key hook as lengths and prefixes only,
and say whether any given file holds one whole.

Usage: python3 p10_precommit_cache.py <cache dir> <rev> <file> [<file> ...]
"""

import ast
import sqlite3
import sys
from pathlib import Path

cache, rev = Path(sys.argv[1]), sys.argv[2]
con = sqlite3.connect(f"file:{cache / 'db.db'}?mode=ro", uri=True)
rows = con.execute("SELECT repo, ref, path FROM repos WHERE repo LIKE '%pre-commit-hooks%'").fetchall()
con.close()
hit = [r for r in rows if r[1] == rev]
print("cached pre-commit-hooks revisions:", sorted({r[1] for r in rows}))
if not hit:
    raise SystemExit(f"no cached clone at {rev}")
path = Path(hit[0][2])
print("clone for", rev, "is", path.name)
src = path / "pre_commit_hooks" / "detect_private_key.py"
tree = ast.parse(src.read_text(encoding="utf-8"))
markers = None
for node in tree.body:
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "BLACKLIST" for t in node.targets):
        markers = [ast.literal_eval(e) for e in node.value.elts]
print("markers:", len(markers))
for m in markers:
    print("   length", len(m), "starts", m[:6])
bad = 0
for f in sys.argv[3:]:
    data = Path(f).read_bytes()
    found = [m for m in markers if m in data]
    if found:
        bad += 1
        print("WHOLE MARKER in", f, [len(m) for m in found])
print(f"files with a whole marker: {bad} of {len(sys.argv) - 3}")
